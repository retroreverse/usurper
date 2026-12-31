	INCLUDE CRTINC.ASM
CODE	SEGMENT BYTE PUBLIC
	ASSUME CS:CODE,DS:DATA
	EXTRN	GetCursor:NEAR,SetCursor:NEAR,Video:NEAR
	PUBLIC	Initialize,CrtInit,CrtSetup

Initialize:
	MOV	AX,Seg0040
	PUSH	DI
	PUSH	ES
	MOV	ES,AX
	MOV	DI,49H
	MOV	AL,ES:[DI]
	PUSH	BX
	MOV	DI,4EH
	MOV	BX,ES:[DI]
	MOV	VideoOffs,BX
	MOV	DI,62H
	MOV	BL,ES:[DI]
	MOV	VideoPage,BL
	POP	BX
	POP	ES
	POP	DI
	CMP	AL,7
	JE	@@1
	CMP	AL,3
	JBE	@@1
	PUSH	DX
	PUSH	CX
	CALL	GetCursor
	MOV	SavedCursor,DX
	XOR	DX,DX
	CALL	SetCursor
	MOV	AX,SegB800
	PUSH	ES
	PUSH	DI
	MOV	ES,AX
	MOV	DI,VideoOffs
	PUSH	AX
	MOV	AL,ES:[DI]
	MOV	SavedChar,AL
	POP	AX
	POP	DI
	POP	ES
	PUSH	BX
	MOV	AH,8
	MOV	BH,VideoPage
	CALL	Video
	POP	BX
	CMP	AL,SavedChar
	JNE	@@reset
	PUSH	DX
	MOV	DL,SavedChar
	XOR	DL,0FFH
	MOV	AX,SegB800
	PUSH	ES
	PUSH	DI
	MOV	ES,AX
	MOV	DI,VideoOffs
	MOV	ES:[DI],DL
	POP	DI
	POP	ES
	PUSH	BX
	PUSH	DX
	MOV	AH,8
	MOV	BH,VideoPage
	CALL	Video
	POP	DX
	POP	BX
	PUSH	CX
	CMP	DL,AL
	JNE	@@notmatch
	MOV	CX,1
@@notmatch:
	MOV	CX,0
	MOV	AX,SegB800
	PUSH	ES
	PUSH	DI
	MOV	ES,AX
	MOV	DI,VideoOffs
	PUSH	DX
	MOV	DL,SavedChar
	MOV	ES:[DI],DL
	POP	DX
	POP	DI
	POP	ES
	PUSH	DX
	MOV	DX,SavedCursor
	CALL	SetCursor
	POP	DX
	PUSH	CX
	PUSH	DX
	MOV	DX,SavedCursor
	CALL	SetCursor
	POP	DX
	POP	CX
	CMP	CX,0
	JE	@@reset
	POP	CX
	POP	DX
	JMP	SHORT @@1
@@reset:
	POP	CX
	POP	DX
	MOV	AX,3
	CALL	CrtInit
@@1:	CALL	CrtSetup
	XOR	BH,BH
	MOV	AH,8
	CALL	Video
	MOV	AL,AH
	AND	AL,7FH
	MOV	NormAttr,AL
	MOV	TextAttr,AL
	MOV	CheckEOF,0
	MOV	ScanCode,0
	MOV	BreakFlag,0
	MOV	CheckBreak,1
	PUSH	DX
	MOV	DX,Seg0040
	MOV	ES,DX
	POP	DX
	MOV	DI,OFFSET Timer
	MOV	BL,ES:[DI]
@@2:	CMP	BL,ES:[DI]
	JE	@@2
	MOV	BL,ES:[DI]
	MOV	AX,-28
	CWD
	CALL	DelayLoop
	NOT	AX
	NOT	DX
	MOV	CX,55
	XOR	BX,BX
	XCHG	BX,AX
	XCHG	DX,AX
	DIV	CX
	XCHG	BX,AX
	DIV	CX
	MOV	DelayCntLo,AX
	MOV	DelayCntHi,BX
	PUSH	DS
	PUSH	CS
	POP	DS
	MOV	DX,OFFSET CtrlBreak
	MOV	AX,251BH
	INT	21H
	POP	DS
	RET

CrtInit:
	PUSH	DX
	MOV	DX,Seg0040
	MOV	ES,DX
	POP	DX
	AND	ES:CrtInfo,0FEH
	CMP	AL,7
	JE	@@1
	CMP	AL,4
	JB	@@1
	MOV	AL,3
@@1:	PUSH	AX
	MOV	AH,0
	CALL	Video
	POP	AX
	OR	AH,AH
	JE	@@2
	MOV	AX,1112H
	MOV	BL,0
	CALL	Video
	MOV	AX,1130H
	MOV	BH,0
	MOV	DL,0
	CALL	Video
	CMP	DL,42
	JNE	@@2
	OR	ES:CrtInfo,1
	MOV	AX,100H
	MOV	CX,600H
	CALL	Video
	MOV	AH,12H
	MOV	BL,20H
	CALL	Video
@@2:	RET

CrtSetup:
	MOV	AH,0FH
	CALL	Video
	PUSH	AX
	MOV	AX,1130H
	MOV	BH,0
	MOV	DL,0
	CALL	Video
	POP	AX
	MOV	CL,0
	OR	DL,DL
	JNE	@@1
	MOV	DL,24
	CMP	AL,3
	JA	@@1
	PUSH	AX
	PUSH	BX
	MOV	AH,12H
	MOV	BL,10H
	CALL	Video
	CMP	BL,10H
	JE	@@noega
	MOV	CL,1
@@noega:
	POP	BX
	POP	AX
@@1:	MOV	DH,DL
	MOV	DL,AH
	DEC	DL
	MOV	AH,0
	CMP	DH,24
	JBE	@@2
	MOV	AH,1
@@2:	MOV	LastMode,AX
	MOV	CurCrtSize,DX
	MOV	CheckSnow,CL
	MOV	DirectVideo,1
	XOR	AX,AX
	MOV	WindMin,AX
	MOV	WindMax,DX
	RET

CtrlBreak:
	PUSH	AX
	PUSH	DS
	MOV	AX,SEG DATA
	MOV	DS,AX
	CMP	CheckBreak,0
	JE	@@1
	MOV	BreakFlag,1
@@1:	POP	DS
	POP	AX
	IRET

DelayLoop:
@@1:	SUB	AX,1
	SBB	DX,0
	JC	@@2
	CMP	BL,ES:[DI]
	JE	@@1
@@2:	RET

CODE	ENDS
	END
