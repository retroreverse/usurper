	INCLUDE CRTINC.ASM
CODE	SEGMENT BYTE PUBLIC
	ASSUME CS:CODE,DS:DATA
	EXTRN	Break:NEAR,WriteChar:NEAR,WriteCrLf:NEAR
	PUBLIC	BreakCheck
BreakCheck:
	CMP	BreakFlag,0
	JNE	@@1
	RET
@@1:	MOV	BreakFlag,0
@@2:	MOV	AH,KbdStatusFn
	INT	16H
	JE	@@3
	MOV	AH,KbdReadFn
	INT	16H
	JMP	SHORT @@2
@@3:	MOV	AL,'^'
	CALL	WriteChar
	MOV	AL,'C'
	CALL	WriteChar
	CALL	WriteCrLf
	JMP	Break
CODE	ENDS
	END
