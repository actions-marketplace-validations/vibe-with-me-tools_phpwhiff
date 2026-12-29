<?php
require $argv[1].'/autoload.php';
define('PHP_CODESNIFFER_VERBOSITY',0); define('PHP_CODESNIFFER_CBF',false);
new PHP_CodeSniffer\Util\Tokens();
$c=new PHP_CodeSniffer\Config(['--standard='.$argv[2],'-q'],false);
$r=new PHP_CodeSniffer\Ruleset($c);
$o=[];
foreach($r->sniffCodes as $code=>$cl){ $t=[]; foreach($r->tokenListeners as $tok=>$ls) if(isset($ls[$cl])) $t[]=PHP_CodeSniffer\Util\Tokens::tokenName($tok); $o[$code]=$t; }
echo json_encode($o);
