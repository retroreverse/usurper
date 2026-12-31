unit Crt;

{$A+,I-,S-,D-}

interface

const
  BW40          = 0;
  CO40          = 1;
  BW80          = 2;
  CO80          = 3;
  Mono          = 7;
  Font8x8       = 256;
  C40           = CO40;
  C80           = CO80;
  Black         = 0;
  Blue          = 1;
  Green         = 2;
  Cyan          = 3;
  Red           = 4;
  Magenta       = 5;
  Brown         = 6;
  LightGray     = 7;
  DarkGray      = 8;
  LightBlue     = 9;
  LightGreen    = 10;
  LightCyan     = 11;
  LightRed      = 12;
  LightMagenta  = 13;
  Yellow        = 14;
  White         = 15;
  Blink         = 128;

var
  CheckBreak: Boolean;
  CheckEOF: Boolean;
  DirectVideo: Boolean;
  CheckSnow: Boolean;
  LastMode: Word;
  TextAttr: Byte;
  WindMin: Word;
  WindMax: Word;

procedure AssignCrt(var F: Text);
function KeyPressed: Boolean;
function ReadKey: Char;
procedure TextMode(Mode: Integer);
procedure Window(X1,Y1,X2,Y2: Byte);
procedure GotoXY(X,Y: Byte);
function WhereX: Byte;
function WhereY: Byte;
procedure ClrScr;
procedure ClrEol;
procedure InsLine;
procedure DelLine;
procedure TextColor(Color: Byte);
procedure TextBackground(Color: Byte);
procedure LowVideo;
procedure HighVideo;
procedure NormVideo;
procedure Delay(MS: Word);
procedure Sound(Hz: Word);
procedure NoSound;

implementation

var
  DelayCntLo: Word;
  DelayCntHi: Word;
  CurCrtSize: Word;
  NormAttr: Byte;
  ScanCode: Byte;
  BreakFlag: Byte;
  KbdReadFn: Byte;
  KbdStatusFn: Byte;
  SavedCursor: Word;
  VideoOffs: Word;
  VideoPage: Byte;
  SavedChar: Byte;

{$L CRTINIT.OBJ}
{$L CRTDELAY.OBJ}
{$L CRTTCOL.OBJ}
{$L CRTTBG.OBJ}
{$L CRTBRK.OBJ}
{$L CRTIO.OBJ}
{$L CRTKEY.OBJ}
{$L CRTCLS.OBJ}
{$L CRTVID.OBJ}
{$L CRTWIN.OBJ}
{$L CRTMODE.OBJ}
{$L CRTGOTO.OBJ}
{$L CRTWX.OBJ}
{$L CRTWY.OBJ}
{$L CRTEOL.OBJ}
{$L CRTUNUS.OBJ}

procedure Initialize; external;
procedure CrtInit; external;
procedure CrtSetup; external;
procedure Delay; external;
procedure TextColor; external;
procedure TextBackground; external;
procedure BreakCheck; external;
procedure AssignCrt; external;
procedure WriteCrLf; external;
procedure WriteChar; external;
function KeyPressed; external;
function ReadKey; external;
procedure ClrScr; external;
procedure GetCursor; external;
procedure SetCursor; external;
procedure Video; external;
procedure Window; external;
procedure TextMode; external;
procedure GotoXY; external;
function WhereX; external;
function WhereY; external;
procedure ClrEol; external;
procedure InsLine; external;
procedure DelLine; external;
procedure LowVideo; external;
procedure HighVideo; external;
procedure NormVideo; external;
procedure Sound; external;
procedure NoSound; external;

procedure Break;
begin
  Halt(255);
end;

function GetKbdFlags: Word; inline($B8/$00/$12/$CD/$16);

procedure InitKeyboard;
var
  Enhanced: Boolean;
  SaveShift: Byte;
  Res: Word;
begin
  KbdReadFn := 0;
  KbdStatusFn := 1;
  SaveShift := Mem[Seg0040:$17];
  Enhanced := False;
  if Lo(GetKbdFlags) = SaveShift then
  begin
    Mem[Seg0040:$17] := SaveShift xor 7;
    Res := GetKbdFlags;
    Enhanced := (Res <> $1200) and ((SaveShift xor 7) = Lo(Res));
    Mem[Seg0040:$17] := SaveShift;
  end;
  if Enhanced then
  begin
    KbdReadFn := $10;
    KbdStatusFn := $11;
  end;
end;

begin
  InitKeyboard;
  Initialize;
  AssignCrt(Input); Reset(Input);
  AssignCrt(Output); Rewrite(Output);
end.
