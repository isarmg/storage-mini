"""SM128 dry-use interlock reference model. No hardware I/O or production firmware."""
from dataclasses import dataclass, field
from math import isfinite, log

# Installed sensor and thermal response budgets: requirements, not proven tolerances.
T_AIR_ERR=0.5
RH_ERR=3.0
SURFACE_ERR=1.0
STATIC_CLEARANCE=3.0
AIR_LAG_MAX=10.0
FRAME_AGE_MAX=2.5
ACTUATOR_LATENCY_MAX=3.0
DEW_SLEW_MAX=0.05 # deg C/s, bounded-ramp qualification only
COAST_DROP_MAX=0.5
DYNAMIC_CLEARANCE=DEW_SLEW_MAX*(AIR_LAG_MAX+FRAME_AGE_MAX+ACTUATOR_LATENCY_MAX)+COAST_DROP_MAX
START_HYST=1.0
DRY_SECONDS=60.0
MIN_OFF_SECONDS=180.0 # minimum, QX1903VDL(H) manufacturer specification p7; hardware timing still unqualified
STEP_MAX=2.0
FRAME_SKEW_MAX=1.0
AIR_IDS=('inlet','interface')
SURFACE_IDS=('dock_coldplate','host_lid','edge_coldspot')

def finite_number(v)->bool:
    return type(v) in (int,float) and isfinite(v)

def dewpoint(t:float,rh:float)->float:
    if not finite_number(t) or not finite_number(rh) or not 0<rh<=100 or not -40<t<80:
        raise ValueError('invalid saturation model input')
    e=log(rh/100)+17.62*t/(243.12+t)
    return 243.12*e/(17.62-e)

def crc8(data:bytes)->int:
    crc=255
    for b in data:
        crc ^= b
        for _ in range(8):
            crc=((crc<<1)^0x31)&255 if crc&128 else (crc<<1)&255
    return crc

def decode_sht45(frame:bytes)->tuple[float,float]:
    """SHT4x V7.3 sections 4.3-4.6; reject CRC or out-of-model values."""
    if len(frame)!=6 or crc8(frame[:2])!=frame[2] or crc8(frame[3:5])!=frame[5]:
        raise ValueError('SHT45 CRC/length failure')
    t=-45+175*int.from_bytes(frame[:2],'big')/65535
    rh=-6+125*int.from_bytes(frame[3:5],'big')/65535
    # Do not clamp a saturated/implausibly dry reading into a trusted frame.
    if not 5<=t<=50 or not 5<=rh<=98:
        raise ValueError('SHT45 outside qualified candidate range')
    return t,rh

def decode_tmp117(word:bytes,data_ready:bool)->float:
    """Fresh conversion flag required; transport diagnostics separate."""
    if len(word)!=2 or data_ready is not True:
        raise ValueError('TMP117 stale/invalid conversion')
    t=int.from_bytes(word,'big',signed=True)/128
    if not 0<=t<=75:
        raise ValueError('TMP117 outside qualified candidate range')
    return t

@dataclass(frozen=True)
class Air:
    t:float
    rh:float
    sample_time:float
    seq:int
    ok:bool=True

@dataclass(frozen=True)
class Surface:
    t:float
    sample_time:float
    seq:int
    ok:bool=True

@dataclass(frozen=True)
class Frame:
    time:float
    air:dict[str,Air]
    surface:dict[str,Surface]
    fans_ok:bool=False # two fan tach + independent overtemp input verified upstream
    condenser_ok:bool=False
    dock_present:bool=False
    dry_detector_ok:bool=False # independent moisture detector dry + self-test
    hw_watchdog_ok:bool=False # independent hardware cut, not implemented here
    configuration_ok:bool=False # fail closed until installation qualified
    cooling_request:bool=False
    reset:bool=False # arm edge only, dry hold required
    requested_c:float=10.0

@dataclass(frozen=True)
class Decision:
    state:str
    compressor_permit:bool
    host_cooling_signal:bool
    dry_recovery_request:bool
    dew_upper_c:float|None
    surface_lower_c:float|None
    floor_c:float|None
    setpoint_c:float|None
    reason:str

@dataclass
class Guard:
    """Reference logic with reset edge; fault latch never clears on a held reset."""
    last_time:float|None=None
    last_seq:dict[str,int]=field(default_factory=dict)
    last_dew:float|None=None
    dry_since:float|None=None
    off_since:float|None=None
    running:bool=False
    latched:bool=False
    reset_old:bool=False
    def _stop(self,t):
        if self.running or self.off_since is None:
            self.off_since=t
        self.running=False
    def _fault(self,t,reason):
        self._stop(t)
        self.latched=True
        self.dry_since=None
        return Decision('FAULT',False,False,True,None,None,None,None,reason)
    def step(self,f:Frame)->Decision:
        t=f.time
        reset_edge=f.reset is True and not self.reset_old
        self.reset_old=f.reset is True
        if not finite_number(t):
            return self._fault(self.last_time or 0,'nonfinite clock')
        old=self.last_time
        if old is not None and (t<=old or t-old>STEP_MAX):
            # Do not move backwards in the timing state.
            self.last_time=max(old,t)
            self.last_dew=None
            return self._fault(self.last_time,'clock/watchdog gap')
        self.last_time=t
        if self.off_since is None:self.off_since=t
        if any(type(v) is not bool for v in (f.cooling_request,f.reset)) or not all(v is True for v in (f.fans_ok,f.condenser_ok,f.dock_present,f.dry_detector_ok,f.hw_watchdog_ok,f.configuration_ok)):
            return self._fault(t,'hardware/dry/configuration interlock')
        if not isinstance(f.air,dict) or not isinstance(f.surface,dict) or set(f.air)!=set(AIR_IDS) or set(f.surface)!=set(SURFACE_IDS) or any(not isinstance(v,Air) for v in f.air.values()) or any(not isinstance(v,Surface) for v in f.surface.values()):
            return self._fault(t,'missing or unexpected sensor')
        samples={**f.air,**f.surface}
        times=[]
        for name,v in samples.items():
            if v.ok is not True or not finite_number(v.sample_time) or not 0<=t-v.sample_time<=FRAME_AGE_MAX or type(v.seq)!=int or v.seq<=self.last_seq.get(name,-1):
                return self._fault(t,'stale/faulted/replayed sensor frame')
            times.append(v.sample_time)
        if max(times)-min(times)>FRAME_SKEW_MAX:
            return self._fault(t,'frame timing skew')
        if any(not finite_number(v.t) or not finite_number(v.rh) or not 5<=v.t<=50 or not 5<=v.rh<=98 for v in f.air.values()) or any(not finite_number(v.t) or not 0<=v.t<=75 for v in f.surface.values()) or not finite_number(f.requested_c) or not 10<=f.requested_c<=50:
            return self._fault(t,'measurement/request out of model')
        self.last_seq={name:v.seq for name,v in samples.items()}
        d=max(dewpoint(v.t+T_AIR_ERR,min(100,v.rh+RH_ERR)) for v in f.air.values())
        s=min(v.t-SURFACE_ERR for v in f.surface.values())
        floor=d+STATIC_CLEARANCE+DYNAMIC_CLEARANCE+SURFACE_ERR
        sp=max(f.requested_c,floor+START_HYST)
        margin=s-d
        if old is not None and self.last_dew is not None and (d-self.last_dew)/(t-old)>DEW_SLEW_MAX+1e-9:
            self.last_dew=d
            return self._fault(t,'fast dewpoint rise exceeds qualification')
        self.last_dew=d
        good=margin>=STATIC_CLEARANCE+DYNAMIC_CLEARANCE
        start_good=margin>=STATIC_CLEARANCE+DYNAMIC_CLEARANCE+START_HYST
        if not good:
            return self._fault(t,'coldest surface below safe screened margin')
        if not start_good:
            self.dry_since=None
        elif self.dry_since is None:
            self.dry_since=t
        dry=(self.dry_since is not None and t-self.dry_since>=DRY_SECONDS)
        rest=t-self.off_since>=MIN_OFF_SECONDS
        if self.latched:
            # A warm steady surface, fresh reset edge and minimum off time required.
            if not (reset_edge and dry and rest):
                return Decision('LATCHED',False,False,True,d,s,floor,sp,'waiting for manual dry reset')
            self.latched=False
            return Decision('ARMED',False,False,True,d,s,floor,sp,'reset accepted; no same-frame start')
        if not f.cooling_request:
            self._stop(t)
            return Decision('IDLE',False,False,False,d,s,floor,sp,'no cooling requested')
        if self.running:
            return Decision('RUN',True,True,False,d,s,floor,sp,'valid continued cooling permit')
        if dry and rest and start_good:
            self.running=True
            return Decision('RUN',True,True,False,d,s,floor,sp,'stable dry start')
        return Decision('WAIT',False,False,False,d,s,floor,sp,'dry-off timing or margin')
