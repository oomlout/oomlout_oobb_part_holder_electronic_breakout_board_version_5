"""Arrange this project in millimetres. The studio supplies the Blender primitives."""
PART = ROOT / "parts" / "oobb_part_holder_electronic_breakout_input_encoder_rotary_qwiic_twist_qwiic_25_4_mm_width_30_5_mm_height_sparkfun_dev_15083"


def arrange(**kwargs):
    bench(145,-3)
    mesh(PART/"3dpr.stl")
    box("Qwiic Twist outline","pcb",(0,0,6.8),(25.4,30.48,1.6),.74)
    for x in (-10.16,10.16):
        for y in (-12.7,12.7):
            hardware("cs10",(x,y,0),(180,0,0),"black")
            hardware("nut3",(x,y,7.6))
    disc("Rotary encoder","steel",(0,0,11),7.4,7,bevel=.8)
    disc("Control knob","black",(0,0,21),9.5,14,bevel=1.1)
    for i in range(40):
        a=i*math.pi/20
        disc("Knurl","dark",(9.45*math.cos(a),9.45*math.sin(a),21),.23,11)
    box("Pointer","white",(0,-5.5,28),(.9,5,.2))
    box("Qwiic plug","white",(0,15,9.2),(8,6,3.3),.35)
    for j,c in enumerate(("black","red","blue","yellow")):
        x=j-1.5
        cable("Qwiic lead",c,[(x,17,9),(x,30,10),(20+x,50,7),(90,38+j,2)],.42)
    camera(146,(0,0,10),(.79,-1.27,1.2))
