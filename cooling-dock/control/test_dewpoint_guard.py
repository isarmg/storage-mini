"""Independent assertions, fault injection and exhaustive boundary sweeps."""
from dataclasses import replace
from itertools import product
from math import isclose
import unittest
from random import Random
from dewpoint_guard import *

def frame(t,*,temp=25,rh=25,surf=24,req=True,reset=False,**kw):
    a={k:Air(temp,rh,t,int(t*10)+1) for k in AIR_IDS}
    s={k:Surface(surf,t,int(t*10)+1) for k in SURFACE_IDS}
    flags={k:True for k in ('fans_ok','condenser_ok','dock_present','dry_detector_ok','hw_watchdog_ok','configuration_ok')};flags.update(kw)
    return Frame(t,a,s,cooling_request=req,reset=reset,**flags)

def warm(g,stop=180):
    for t in range(stop+1):
        d=g.step(frame(t))
    return d

class GuardTest(unittest.TestCase):
    def test_datasheet_crc(self):
        self.assertEqual(crc8(bytes.fromhex('beef')),0x92)
        raw=lambda t,rh: (int((t+45)/175*65535),int((rh+6)/125*65535))
        a,b=raw(25,40)
        def chunk(x):
            w=x.to_bytes(2,'big');return w+bytes([crc8(w)])
        ok=chunk(a)+chunk(b)
        t,h=decode_sht45(ok)
        self.assertAlmostEqual(t,25,places=2);self.assertAlmostEqual(h,40,places=2)
        for bit in range(48):
            x=bytearray(ok);x[bit//8]^=1<<(bit%8)
            with self.assertRaises(ValueError):decode_sht45(bytes(x))
        self.assertAlmostEqual(decode_tmp117(bytes.fromhex('0c80'),True),25)
        with self.assertRaises(ValueError):decode_tmp117(bytes.fromhex('0c80'),False)
        with self.assertRaises(ValueError):decode_tmp117(bytes.fromhex('f380'),True)
    def test_start_idle_and_deadtime(self):
        g=Guard()
        for t in range(180):
            self.assertFalse(g.step(frame(t)).compressor_permit)
        self.assertTrue(g.step(frame(180)).compressor_permit)
        self.assertFalse(g.step(frame(181,req=False)).compressor_permit)
        for t in range(182,361):
            self.assertFalse(g.step(frame(t)).compressor_permit)
        self.assertTrue(g.step(frame(361)).compressor_permit)
    def test_no_autoreset_and_held_reset(self):
        g=Guard();self.assertTrue(warm(g).compressor_permit)
        self.assertEqual(g.step(frame(181,dry_detector_ok=False)).state,'FAULT')
        for t in range(182,362):
            self.assertFalse(g.step(frame(t,reset=True)).compressor_permit)
        self.assertFalse(g.step(frame(362,reset=False)).compressor_permit)
        self.assertEqual(g.step(frame(363,reset=True)).state,'ARMED')
        self.assertTrue(g.step(frame(364)).compressor_permit)
    def test_all_hardware_permutations(self):
        k=['fans_ok','condenser_ok','dock_present','dry_detector_ok','hw_watchdog_ok','configuration_ok']
        for b in product([False,True],repeat=len(k)):
            g=Guard();warm(g)
            d=g.step(replace(frame(181),**dict(zip(k,b))))
            self.assertEqual(d.compressor_permit,all(b))
            self.assertEqual(d.host_cooling_signal,all(b))
            if not all(b):self.assertTrue(g.latched)
    def test_all_sensor_failures(self):
        # Each of five sensors by itself must veto. Faulty low RH or warm surface never voted away.
        for k in AIR_IDS+SURFACE_IDS:
            for mode in ['missing','bad','stale','future','replay','nan','skew']:
                g=Guard();warm(g);f=frame(181)
                src=f.air if k in AIR_IDS else f.surface
                v=src[k]
                if mode=='missing':del src[k]
                else:
                    changes={'bad':{'ok':False},'stale':{'sample_time':178},'future':{'sample_time':182},
                             'replay':{'seq':1801},'nan':{'t':float('nan')},'skew':{'sample_time':179.8}}[mode]
                    src[k]=replace(v,**changes)
                self.assertFalse(g.step(f).compressor_permit,(k,mode))
                self.assertTrue(g.latched)
    def test_unwired_default_cannot_enable(self):
        f=frame(1);g=Guard(running=True,last_time=0)
        self.assertFalse(g.step(Frame(1,f.air,f.surface,configuration_ok=True,cooling_request=True)).compressor_permit)
    def test_corrupt_typed_inputs(self):
        for changes in [{'fans_ok':'false'},{'cooling_request':1},{'reset':1},{'air':None},{'requested_c':'10'},{'time':'181'}]:
            g=Guard();warm(g)
            self.assertFalse(g.step(replace(frame(181),**changes)).compressor_permit)
    def test_watchdog_gap_and_backwards(self):
        for t in [180,179,183,float('nan')]:
            g=Guard();warm(g)
            self.assertFalse(g.step(frame(t if isfinite(t) else 181) if isfinite(t) else replace(frame(181),time=t)).compressor_permit)
    def test_surface_worst_and_air_worst(self):
        g=Guard();warm(g);f=frame(181)
        f.surface['edge_coldspot']=replace(f.surface['edge_coldspot'],t=4)
        self.assertFalse(g.step(f).compressor_permit)
        g=Guard()
        for t in range(180):
            f=frame(t);f.air['interface']=replace(f.air['interface'],rh=85)
            self.assertFalse(g.step(f).compressor_permit)
    def test_boundary_exhaustive(self):
        n=0
        for ta in range(5,51,5):
            for rh in range(5,99,3):
                d=dewpoint(ta+.5,min(100,rh+3))
                for eps in [-.1,.1]:
                    sc=d+3+DYNAMIC_CLEARANCE+1+eps
                    if not 0<=sc<=75:continue
                    g=Guard(running=True,last_time=0,off_since=0)
                    x=g.step(frame(1,temp=ta,rh=rh,surf=sc))
                    self.assertEqual(x.compressor_permit,eps>0,(ta,rh,eps))
                    n+=1
        self.assertEqual(n,570)
    def test_fast_rise_veto(self):
        g=Guard();warm(g)
        self.assertFalse(g.step(frame(181,rh=26)).compressor_permit)
        self.assertTrue(g.latched)
    def test_random_reference_margin(self):
        rng=Random(34827)
        for _ in range(2000):
            f=frame(1,temp=rng.uniform(5,50),rh=rng.uniform(5,98),surf=rng.uniform(0,75))
            f.air['interface']=Air(rng.uniform(5,50),rng.uniform(5,98),1,11)
            f.surface['edge_coldspot']=Surface(rng.uniform(0,75),1,11)
            d=Guard(running=True,last_time=0,off_since=0).step(f)
            if d.compressor_permit:
                # Independent vapour-pressure computation using the inverse ratio.
                from math import exp
                e=max(6.112*exp(17.62*(v.t+.5)/(243.12+v.t+.5))*min(100,v.rh+3)/100 for v in f.air.values())
                lowest=min(v.t for v in f.surface.values())-1-3-DYNAMIC_CLEARANCE
                self.assertGreaterEqual(6.112*exp(17.62*lowest/(243.12+lowest)),e-1e-10)
                self.assertTrue(d.host_cooling_signal)
if __name__=='__main__':unittest.main()
