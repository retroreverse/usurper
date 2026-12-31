	INCLUDE CRTINC.ASM
CODE	SEGMENT BYTE PUBLIC
	ASSUME CS:CODE,DS:DATA
	EXTRN	BreakCheck:NEAR
	PUBLIC	KeyPressed,ReadKey
KeyPressed:
	CMP	ScanCode,0
	JNE	@@1
	MOV	AH,KbdStatusFn
	INT	16H
	MOV	AL,0
	JE	@@2
@@1:	MOV	AL,1
@@2:	RETF
ReadKey:
	MOV	AL,ScanCode
	MOV	ScanCode,0
	OR	AL,AL
	JNE	@@1
	MOV	AH,KbdReadFn
	INT	16H
	CMP	AL,0E0H
	JNE	@@2
	CMP	AH,46H
	JBE	@@2
	XOR	AL,AL
@@2:	OR	AL,AL
	JNE	@@1
	MOV	ScanCode,AH
@@1:	CALL	BreakCheck
	RETF
CODE	ENDS
	END
