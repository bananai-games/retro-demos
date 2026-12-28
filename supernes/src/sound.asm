; The sound chip's own program: eight voices, each with a list of bars; a bar is a
; list of (ticks to wait, note, instrument). The Super Nintendo says when a tick is.
norom
arch spc700
org $000000
base $0200
!last = $02
!step = $03
!bar = $04
!on = $05
!off = $06
!bit = $07
!v = $08
!w = $0A
!n = $0C
!ptr = $10              ; and the high halves at $18
!wait = $20
!age = $28
!lo = $30
!hi = $38
!ins = $40
start:	clrp
	mov x,#$CF
	mov sp,x
	mov $F1,#$00
	mov x,#$00
-	mov a,first+x
	bmi +
	mov $F2,a
	mov a,first+1+x
	mov $F3,a
	inc x
	inc x
	bra -
+	mov a,#$00
	mov !last,a
	mov !step,a
	mov !bar,a
	mov x,#$07
-	mov !age+x,a
	mov !lo+x,a
	mov !hi+x,a
	mov !ins+x,a
	dec x
	bpl -
wait:	mov a,$F4
	cmp a,!last
	beq wait
	inc !last
	call tick
	bra wait
tick:	mov a,!step
	bne .same
	mov x,#$07              ; a new bar: every voice's list
.list	mov a,x
	asl a
	mov y,a
	mov a,ORDERS+y
	mov !w,a
	mov a,ORDERS+1+y
	mov !w+1,a
	mov a,!bar
	asl a
	mov y,a
	mov a,(!w)+y
	mov !ptr+x,a
	inc y
	mov a,(!w)+y
	mov !ptr+8+x,a
	call next
	mov !wait+x,a
	dec x
	bpl .list
.same	inc !step
	cmp !step,#!BAR
	bne +
	mov !step,#$00
	inc !bar
	cmp !bar,#!BARS
	bne +
	mov !bar,#$00
+	mov !on,#$00
	mov !off,#$00
	mov !bit,#$80
	mov x,#$07
.voice	mov !v,x
	inc !age+x
	bne +
	dec !age+x
+	dec !wait+x
	bne .hold
	call next               ; the note
	mov !n,a
	push a
	call next               ; who plays it
	mov !w,a
	call next
	mov !wait+x,a
	pop a
	beq .quiet
	mov y,a
	mov a,PITCH_LO+y
	mov !lo+x,a
	mov a,PITCH_HI+y
	mov !hi+x,a
	mov a,#$00
	mov !age+x,a
	or !on,!bit
	mov a,!w
	mov !ins+x,a
	mov y,a
	mov a,x
	xcn a
	mov $F2,a               ; volume left, right, then source and envelope
	mov a,INS_L+y
	mov $F3,a
	inc $F2
	mov a,INS_R+y
	mov $F3,a
	inc $F2
	inc $F2
	inc $F2
	mov a,INS_S+y
	mov $F3,a
	inc $F2
	mov a,INS_A+y
	mov $F3,a
	inc $F2
	mov a,INS_D+y
	mov $F3,a
	call pitch
	bra .done
.quiet	or !off,!bit
	bra .done
.hold	mov a,!ins+x
	mov y,a
	mov a,INS_V+y           ; does this one tremble?
	beq .done
	mov a,!age+x
	cmp a,#$10
	bcc .done
	call shake
.done	lsr !bit
	mov x,!v
	dec x
	bmi +
	jmp .voice
+	mov $F2,#$5C
	mov $F3,!off
	mov $F2,#$4C
	mov $F3,!on
	ret
next:	mov a,!ptr+x
	mov !w+4,a
	mov a,!ptr+8+x
	mov !w+5,a
	mov y,#$00
	mov a,(!w+4)+y
	inc !ptr+x
	bne +
	inc !ptr+8+x
+	cmp a,#$00
	ret
pitch:	mov a,x
	xcn a
	or a,#$02
	mov $F2,a
	mov a,!lo+x
	mov $F3,a
	inc $F2
	mov a,!hi+x
	mov $F3,a
	ret
shake:	and a,#$0F              ; pitch +- a little of itself
	mov y,a
	mov a,SINE+y
	mov !w+2,a
	mov a,!hi+x
	inc a
	mov y,a
	mov a,!w+2
	bmi .down
	mul ya                  ; up
	mov !w,a
	mov !w+1,y
	clrc
	mov a,!lo+x
	adc a,!w
	mov !w,a
	mov a,!hi+x
	adc a,!w+1
	mov !w+1,a
	bra .set
.down	eor a,#$FF
	inc a
	mul ya
	mov !w,a
	mov !w+1,y
	setc
	mov a,!lo+x
	sbc a,!w
	mov !w,a
	mov a,!hi+x
	sbc a,!w+1
	mov !w+1,a
.set	mov a,x
	xcn a
	or a,#$02
	mov $F2,a
	mov $F3,!w
	inc $F2
	mov $F3,!w+1
	ret
first:	db $6C,$60, $4C,$00, $5C,$FF, $0C,$54, $1C,$54, $2C,$28, $3C,$28, $0D,$38
	db $2D,$00, $3D,$00, $4D,!ECHO, $5D,!DIR, $6D,!ESA, $7D,!EDL, $5C,$00
	db $0F,$58, $1F,$10, $2F,$08, $3F,$06, $4F,$04, $5F,$02, $6F,$00, $7F,$00, $6C,$00, $FF
