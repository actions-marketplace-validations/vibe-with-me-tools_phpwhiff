<?php // The tokens of PHP itself, in the form `phpwhiff --dump` prints. For tests/lexer comparison.
$ch=['('=>'T_OPEN_PARENTHESIS',')'=>'T_CLOSE_PARENTHESIS','{'=>'T_OPEN_CURLY_BRACKET','}'=>'T_CLOSE_CURLY_BRACKET','['=>'T_OPEN_SQUARE_BRACKET',']'=>'T_CLOSE_SQUARE_BRACKET',';'=>'T_SEMICOLON',','=>'T_COMMA','~'=>'T_BITWISE_NOT','@'=>'T_ASPERAND','$'=>'T_DOLLAR','='=>'T_EQUAL','!'=>'T_BOOLEAN_NOT','<'=>'T_LESS_THAN','>'=>'T_GREATER_THAN','+'=>'T_PLUS','-'=>'T_MINUS','*'=>'T_MULTIPLY','/'=>'T_DIVIDE','%'=>'T_MODULUS','.'=>'T_STRING_CONCAT','|'=>'T_BITWISE_OR','^'=>'T_BITWISE_XOR',':'=>'T_COLON','?'=>'T_INLINE_THEN','"'=>'T_DOUBLE_QUOTED_STRING','b"'=>'T_DOUBLE_QUOTED_STRING','B"'=>'T_DOUBLE_QUOTED_STRING','`'=>'T_BACKTICK','&'=>'T_BITWISE_AND'];
$bad=0;$n=0;$list=[];
foreach (file($argv[2], FILE_IGNORE_NEW_LINES) as $f) {
    $o='';
    foreach (@token_get_all(file_get_contents($f)) as $t) {
        if (is_array($t)) { $k=token_name($t[0]); if ($k==='T_DOUBLE_COLON') $k='T_PAAMAYIM_NEKUDOTAYIM'; if (strncmp($k,'T_AMPERSAND',11)===0) $k='T_BITWISE_AND'; $o.=$k.' '.strlen($t[1])."\n"; }
        else $o.=$ch[$t].' '.strlen($t)."\n";
    }
    $n++; $mine=shell_exec(escapeshellarg($argv[1]).' --dump '.escapeshellarg($f));
    if ($mine!==$o) { $bad++; if ($bad<6) { $a=explode("\n",$o);$b=explode("\n",(string)$mine); $at=0; foreach($a as $i=>$x){ if(($b[$i]??'')!==$x){ echo "$f token $i after byte $at: php=$x mine=".($b[$i]??'-')."\n"; break; } $at+=(int)substr(strrchr($x,' '),1);} } }
}
echo "$n files, $bad differ\n";
