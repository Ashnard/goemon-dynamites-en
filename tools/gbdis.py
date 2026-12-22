"""SM83 disassembler. python tools/gbdis.py BANK:ADDR [bytes] [rom]"""
import sys
R=['b','c','d','e','h','l','[hl]','a']; RP=['bc','de','hl','sp']; RQ=['bc','de','hl','af']
CC=['nz','z','nc','c']; ALU=['add','adc','sub','sbc','and','xor','or','cp']
ROT=['rlc','rrc','rl','rr','sla','sra','swap','srl']
def one(d,o,pc):
    b=d[o]; n=lambda:d[o+1]; w=lambda:d[o+1]|d[o+2]<<8
    x,y,z=b>>6,b>>3&7,b&7
    rel=lambda:(pc+2+(n()^0x80)-0x80)&0xffff
    if b==0xcb:
        c=n(); X,Y,Z=c>>6,c>>3&7,c&7
        return 2,(f'{ROT[Y]} {R[Z]}' if X==0 else f"{['','bit','res','set'][X]} {Y},{R[Z]}")
    if x==1: return (1,'halt') if b==0x76 else (1,f'ld {R[y]},{R[z]}')
    if x==2: return 1,f'{ALU[y]} {R[z]}'
    if x==0:
        if z==0:
            if y==0: return 1,'nop'
            if y==1: return 3,f'ld [${w():04x}],sp'
            if y==2: return 2,'stop'
            if y==3: return 2,f'jr ${rel():04x}'
            return 2,f'jr {CC[y-4]},${rel():04x}'
        if z==1: return (1,f'add hl,{RP[y>>1]}') if y&1 else (3,f'ld {RP[y>>1]},${w():04x}')
        if z==2: return 1,['ld [bc],a','ld a,[bc]','ld [de],a','ld a,[de]','ld [hl+],a','ld a,[hl+]','ld [hl-],a','ld a,[hl-]'][y]
        if z==3: return 1,f"{'dec' if y&1 else 'inc'} {RP[y>>1]}"
        if z==4: return 1,f'inc {R[y]}'
        if z==5: return 1,f'dec {R[y]}'
        if z==6: return 2,f'ld {R[y]},${n():02x}'
        return 1,['rlca','rrca','rla','rra','daa','cpl','scf','ccf'][y]
    if z==0:
        if y<4: return 1,f'ret {CC[y]}'
        return 2,[f'ldh [$ff{n():02x}],a',f'add sp,${n():02x}',f'ldh a,[$ff{n():02x}]',f'ld hl,sp+${n():02x}'][y-4]
    if z==1:
        if y&1: return 1,['ret','reti','jp hl','ld sp,hl'][y>>1]
        return 1,f'pop {RQ[y>>1]}'
    if z==2:
        if y<4: return 3,f'jp {CC[y]},${w():04x}'
        return [(1,'ldh [c],a'),(3,f'ld [${w():04x}],a'),(1,'ldh a,[c]'),(3,f'ld a,[${w():04x}]')][y-4]
    if z==3: return {0:lambda:(3,f'jp ${w():04x}'),6:lambda:(1,'di'),7:lambda:(1,'ei')}.get(y,lambda:(1,f'db ${b:02x}'))()
    if z==4: return (3,f'call {CC[y]},${w():04x}') if y<4 else (1,f'db ${b:02x}')
    if z==5:
        if y&1==0: return 1,f'push {RQ[y>>1]}'
        return (3,f'call ${w():04x}') if y==1 else (1,f'db ${b:02x}')
    if z==6: return 2,f'{ALU[y]} ${n():02x}'
    return 1,f'rst ${y*8:02x}'
def dis(d,bank,addr,length):
    d=d+b'\0\0\0'; o=addr if addr<0x4000 else bank*0x4000+addr-0x4000; end=o+length
    while o<end:
        l,t=one(d,o,addr); yield addr,d[o:o+l],t; o+=l; addr+=l
if __name__=='__main__':
    b,a=sys.argv[1].split(':'); n=int(sys.argv[2],0) if len(sys.argv)>2 else 0x80
    d=open(sys.argv[3] if len(sys.argv)>3 else 'rom.gbc','rb').read()
    for a,by,t in dis(d,int(b,16),int(a,16),n): print(f'{a:04x} {by.hex():6} {t}')
