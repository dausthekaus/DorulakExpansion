"""Rebuild the outer hardware on the salvage rig before fitting each body."""
for ob in list(master.all_objects):
 if ob.name.startswith(('Crown spline','Respirator','Intake','Breathing block','Cartridge','Adapter bay','Contact slot','Generator lid','Radiator slot','Vent lip','Split jaw','Smoke highlight')):
  D.objects.remove(ob,do_unlink=True)
part(0,'Head')
# Cut-down furnace door hinged over the visor. One cracked amber inspection slit.
shell('Pot rim','iron',[(18.12,0,-.21,1.23,1.64),(18.3,0,-.25,1.25,1.69)],.025,12,.64)
panel('Welders mask','iron',[(-.72,16.57),(.58,16.53),(.94,17.09),(1.03,18.46),(.76,18.75),(-.93,18.63),(-1.04,17.46)],-1.87,.48,.045)
panel('Boiler cheek','rust',[(-.56,16.59),(.54,16.56),(.86,17.43),(-.87,17.54)],-1.966,.2)
box('Optics rebate','black',0,-1.964,17.94,1.886,.19,.573)
box('Amber glass','glaze',0,-2.061,17.948,1.58,.037,.194)
for x in (-.56,.32):box('Lens guard','iron',x,-2.1,17.94,.089,.089,.474)
for x in (-.79,.79):
 for z in (18.41,17.43):rivet(x,-1.974,z,.079)
for i in range(5):
 x=(i-2)*.211
 box('Torch cut vent','black',x,-1.991,17.04,.125,.101,.549-abs(x)*.28)
for side in (-1,1):
 part(0,'Head',side)
 line('Visor hinge','alloy',[(1,-1.69,18.31),(1.217,-1.17,18.23),(1.224,-.24,18)],.121)
# A lopsided plough blade and old road sign form the breastplate.
part(1,'Spine2')
panel('Sternal plough','iron',[(-1.47,13.8),(.13,13.43),(.4,15.44),(-.77,15.7),(-1.64,15.03)],lambda x,z:-2.06+.252*x*x+.26*(z-14),.38,.044)
panel('Sternal scrap','rust',[(.03,13.73),(1.5,13.92),(1.68,14.81),(.74,15.5),(-.19,15.23)],lambda x,z:-2.15+.268*x*x+.29*(z-14),.39,.032)
for x,z in [(-1.28,14.15),(-.64,15.32),(.21,14.06),(1.31,14.27),(.81,15.19)]:
 circle('Sternal bolt','alloy',(x,-2.25+.259*x*x+.278*(z-14),z),.108,.22,N=6)
for i in range(3):
 x=-1.17+i*.302
 line('Sternal tally','ivory',[(x,-2.15+.245*x*x,14.38),(x+.26,-2.118+.24*(x+.26)**2,14.95)],.045,N=6)
# Parallel scavenged pressure bottles, cage and bent exhaust.
for side in (-1,1):
 part(1,'Spine2',side)
 band('Fuel flask','rust' if side>0 else 'ochre',14.61,.565,2.249,.493,.481,2.43)
 for z in (13.54,14.94,15.72):band('Tank iron','iron',z,.565,2.249,.539,.535,.181)
 band('Regulator','alloy',15.978,.565,2.249,.221,.221,.35)
 for z in (13.8,15.32):box('Cage','iron',.57,2.749,z,1.145,.14,.134)
 line('Crash hoop','alloy',[(1.02,1.84,13.44),(1.14,2.77,13.55),(1.14,2.77,15.79),(1.02,1.84,15.93)],.085)
part(1,'Spine2')
line('Tailpipe','iron',[(-.54,2.27,16.03),(-.54,2.27,16.43),(-1.21,2.27,16.76),(-1.21,2.27,17.55)],.176)
band('Pipe collar','alloy',17.49,-1.21,2.27,.206,.206,.14)
band('Pipe mouth','black',17.565,-1.21,2.27,.146,.146,.018)
part(2,'*UpperArm',-1)
shell('Axle guard','ochre',[(14.55,2.29,.31,.889,1.192,-.56),(15.64,2.24,.33,.94,1.21,-.38),(16.225,2.02,.34,.74,.974,-.2)],.05,10,.51)
for x in (1.73,2.19,2.65):rivet(x,-.91,15.29-.29*(x-2.19),.099)
for x,z in [(2.18,16.08),(2.59,15.97),(2.92,15.46)]:
 sweep('Broken studs','alloy',[(x,.32,z,.193,.19),(x+.284,.32,z+.63,.048,.055)],(0,1,0),6)
for side in (-1,1):
 part(2,'*Forearm',side)
 panel('Saw guard','iron' if side==1 else 'rust',[(1.41,9.58),(2.154,9.47),(2.359,11.57),(1.93,12.019),(1.21,11.85)],lambda x,z:-.137-.121*(z-10),.26)
 for z in (9.9,11.49):rivet(1.83,-.156-.121*(z-10),z,.087)
 part(3,'*Thigh',side)
 if side==1:
  panel('Broken thigh plate','ochre',[(.47,6.79),(1.59,6.47),(1.91,8.28),(.638,8.5)],-1.098,.327)
 for z in [6.4,7.93]:band('Ram strap','hide',z,1.062,.222,.98,1.078,.205)
 for x in [1.91,2.121]:
  line('Thigh ratchet','iron',[(x,.15,5.78),(x+.05,.15,8.066)],.097)
 part(3,'*Calf',side)
 line('Piston','alloy',[(1.691,.15,2.15),(1.94,.15,5.44)],.114)
 line('Barrel','iron',[(1.669,.15,1.95),(1.826,.15,3.91)],.191)
 for z in [2.25,3.68]:band('Hydraulic clamp','rust',z,1.696+.074*(z-2),.15,.229,.225,.19)
 part(4,'*Foot',side)
 box('Toe bumper','iron',1.07,-2.12,.109,1.26,.31,.491)
 for x in (.69,1.43):rivet(x,-2.291,.12,.082)
