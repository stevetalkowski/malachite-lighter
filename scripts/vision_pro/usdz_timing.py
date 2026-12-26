"""usdz_timing.py - the timing of the film (scripts/fx.py) as plain functions, for the Vision Pro animation. Seconds from the moment the thumb starts to press."""
import math, numpy as np
STROKE,SNAP,T_IGNITE=.125,.115,.018
def ease(x): x=min(max(x,0.),1.); return x*x*x*(x*(6*x-15)+10)
def press(t,hold):
    """0..1 travel of the thumb lever: quick stroke, held while the flame burns, released, snaps shut with a tiny rebound"""
    if t<=0: return 0.
    if t<hold: a=max(t-STROKE,0); return min(max(ease(t/STROKE)-.03*math.exp(-a*26)*abs(math.sin(a*50)),0),1)
    b=max(t-hold-SNAP,0); return min(max(1-ease((t-hold)/SNAP)+.035*math.exp(-b*24)*abs(math.sin(b*34)),0),1)
def flame(t,hold):
    """0..1 height of the flame: full 2 pictures after the thumb, gone when the cap comes down on it"""
    if t<=T_IGNITE: return 0.
    g=min(max((t-T_IGNITE)/.07,0),1); fl=.10*math.sin(t*23.1)+.07*math.sin(t*37.7+1.3)+.05*math.sin(t*61.+.4); return g*(1+.12*math.exp(-max(t-.12,0)*9))*(1-ease((t-hold-.045)/.075))*(1+.09*4*fl*min(max(t,0)*3,1)*.8)
def gust(t,hold): return -.75*math.exp(-t*5.5)*math.cos(t*15.)+.20*math.sin(t*8.3+.6)+.13*math.sin(t*13.7+2.)+.07*math.sin(t*22.9)-.9*ease((t-hold)/.08) if t>0 else 0.
