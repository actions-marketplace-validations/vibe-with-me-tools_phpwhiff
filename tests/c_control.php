<?php
switch($kind){
    case 1:
        run();
    case 2 :
        stop(); break;
    default:
        $a = $b ? 1 : 2;
}
while ( $a ) {
    $a--;
}
do {
    $i ++;
} while($i < 3) ;
try {
    risky();
}
catch(Exception $e) {
}
IF (TRUE && $a
    || $b) {
    echo "a long line that goes on and on, past the hundred and twenty characters that the standard allows for one line of code";
}
