"""A1 chassis coordinates (mm). The SSD centre is not the connector centre."""
PITCH = 32.0
DRIVE_Y = (-33.75, -1.75, 30.25)
GH_X = (53.65, 54.45, 52.60)
# SFF-TA-1006 Fig. 5-1 and Fig. 6-1. B1 is toward positive Y in this view.
OFFSET = 31.5/2 - 11.23 - (8.1 - 8.015)
SOCKETS = tuple((x,round(y+OFFSET,4)) for x,y in zip(GH_X,DRIVE_Y))
# Limits of the clear strips between adjacent guide-slot mouths.
ARM_TOP, ARM_BOTTOM = 13.93 + 1.09/2 + .5, PITCH - 14.08 - 1.6/2 - .5
TIP = 46.25
SETBACK = .32


def right_edge(planes):
    # Inset each tangent of the convex G4 inner profile, then connect samples
    # with inscribed chords. The top wing and the end strip share this edge.
    def x(y):
        return min((-b*y-c-SETBACK)/a for a,b,c in planes if a>0)
    ys = [50.5]+list(range(50,24,-1))+[-v for v in range(25,61)]+[-60.5]
    return [(round(x(y),5),y) for y in ys]


def body(gh,cy):
    # C1 includes the tongue. C2=6 minimum. Use the full-width region for
    # collision checks and show the plug separately. GH to G is 2.99 mm.
    y = round(cy-OFFSET,4)
    left,end = gh-2.99-111.49, gh-2.99
    return [(left,y-15.75),(end-6,y-15.75),(end-6,cy+.085-9.24),
            (end,cy+.085-9.24),(end,cy+.085+9.24),(end-6,cy+.085+9.24),
            (end-6,y+15.75),(left,y+15.75)]
