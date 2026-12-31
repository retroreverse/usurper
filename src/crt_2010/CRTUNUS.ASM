	INCLUDE CRTINC.ASM
CODE	SEGMENT BYTE PUBLIC
	ASSUME CS:CODE,DS:DATA
	EXTRN	GetCursor:NEAR,Video:NEAR
	PUBLIC	InsLine,DelLine,LowVideo,HighVideo,NormVideo,Sound,NoSound
InsLine:
	MOV	AX,7*256+1
	JMP	SHORT InsDelLine
DelLine:
	MOV	AX,6*256+1
InsDelLine:
	PUSH	AX
	CALL	GetCursor
	POP	AX
	MOV	BH,TextAttr
	MOV	CL,WindMin.X
	MOV	CH,DH
	MOV	DX,WindMax
	CMP	CH,DH
	JNE	@@1
	XOR	AL,AL
@@1:	CALL	Video
	RETF
LowVideo:
	AND	TextAttr,0F7H
	RETF
HighVideo:
	OR	TextAttr,8
	RETF
NormVideo:
	MOV	AL,NormAttr
	MOV	TextAttr,AL
	RETF
Sound:
	MOV	BX,SP
	MOV	BX,SS:[BX+4]
	MOV	AX,34DDH
	MOV	DX,0012H
	CMP	DX,BX
	JNC	@@2
	DIV	BX
	MOV	BX,AX
	IN	AL,61H
	TEST	AL,3
	JNZ	@@1
	OR	AL,3
	OUT	61H,AL
	MOV	AL,0B6H
	OUT	43H,AL
@@1:	MOV	AL,BL
	OUT	42H,AL
	MOV	AL,BH
	OUT	42H,AL
@@2:	RETF	2
NoSound:
	IN	AL,61H
	AND	AL,0FCH
	OUT	61H,AL
	RETF
CODE	ENDS
	END
