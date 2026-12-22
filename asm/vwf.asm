; Proportional text for the bank-3 script engine. Runs with WRAM bank 4 mapped.
; Engine vars: d008 flags (bit0 red) d015 next tile buffer d019 y d01a x d02a tile no
vwf_char:                      ; b=page c=code ($30+)
  ld a,c
  sub $30
  jr render
vwf_num:                       ; a=$21 blank digit, $22-$2b digits
  sub $22
  jr nc,.dig
  ld a,G_BLANK
  jr render
.dig:
  add G_ZERO
render:
  ld e,a
  ld d,0
  ld hl,WIDTHS
  add hl,de
  ld a,[hl]
  ld [V_W],a
  ld h,d
  ld l,e
  add hl,hl
  add hl,hl
  add hl,hl
  ld de,FONT
  add hl,de
  push hl
  call check_open
  ld a,[V_PX]
  or a
  call z,newtile
  pop de
  ld a,[V_TP]
  ld l,a
  ld a,[V_TP+1]
  ld h,a
  ld a,8
.row:
  push af
  ld a,[de]
  inc de
  push de
  ld b,a
  ld c,0
  ld a,[V_PX]
  or a
  jr z,.nosh
.sh:
  srl b
  rr c
  dec a
  jr nz,.sh
.nosh:
  ld a,b
  cpl
  ld b,a
  ld a,[$d008]
  bit 0,a
  jr nz,.red
  ld a,[hl]
  and b
  ld [hl],a
.red:
  inc hl
  ld a,[hl]
  and b
  ld [hl+],a
  pop de
  pop af
  push af
  push hl
  ld hl,V_OV-1                 ; overflow rows stored V_OV+7..V_OV+0
  add l
  ld l,a
  ld [hl],c
  pop hl
  pop af
  dec a
  jr nz,.row
  ld a,[V_W]
  ld b,a
  ld a,[V_PX]
  add b
  cp 8
  jr c,.stay
  sub 8
  ld [V_PX],a
  ld hl,$d01a
  inc [hl]
  or a
  jr z,.save
  call newtile
  ld a,[V_TP]
  ld l,a
  ld a,[V_TP+1]
  ld h,a
  ld de,V_OV+7
  ld b,8
.ov:
  ld a,[de]
  dec de
  cpl
  ld c,a
  ld a,[$d008]
  bit 0,a
  jr nz,.red2
  ld a,[hl]
  and c
  ld [hl],a
.red2:
  inc hl
  ld a,[hl]
  and c
  ld [hl+],a
  dec b
  jr nz,.ov
  jr .save
.stay:
  ld [V_PX],a
.save:
  ld hl,$d019
  ld a,[hl+]
  ld [V_SY],a
  ld a,[hl]
  ld [V_SX],a
  ld hl,$d015
  ld a,[hl+]
  ld [V_SB],a
  ld a,[hl]
  ld [V_SB+1],a
  ld hl,$d0a1
  set 0,[hl]
  scf
  ret

newtile:                       ; allocate next buffer tile, blank it, put it on the map at (y,x)
  call $44c1
  ld a,e
  ld [V_TP],a
  ld a,d
  ld [V_TP+1],a
  ld a,$ff
  ld b,16
.f:
  ld [de],a
  inc de
  dec b
  jr nz,.f
  ld hl,$d019
  rst $08
  ld a,[$d02a]
  ld e,a
  jp $4510

check_open:                    ; V_PX=0 unless the pen is still inside the last drawn tile
  ld hl,$d019
  ld a,[V_SY]
  cp [hl]
  jr nz,.no
  inc hl
  ld a,[V_SX]
  cp [hl]
  jr nz,.no
  ld hl,$d015
  ld a,[V_SB]
  cp [hl]
  jr nz,.no
  inc hl
  ld a,[V_SB+1]
  cp [hl]
  ret z
.no:
  xor a
  ld [V_PX],a
  ret

cell_adv1:
  ld d,1
cell_advd:                     ; move d whole cells, first leaving a part-drawn tile
  push de
  call check_open
  pop de
  ld a,[V_PX]
  or a
  jr z,.n
  inc d
.n:
  ld a,[$d01a]
  add d
  ld [$d01a],a
  ret

blink_end:                     ; hl=d01a on entry -> b = last column of the text
  ld b,[hl]
  push bc
  call check_open
  pop bc
  ld a,[V_PX]
  or a
  jr nz,.k
  dec b
.k:
  ld hl,$d030
  ret

opt_end:                       ; h=x l=y a=option index
  push af
  push hl
  call check_open
  pop hl
  ld a,[V_PX]
  or a
  jr nz,.k
  dec h
.k:
  pop af
  jp $54ab
