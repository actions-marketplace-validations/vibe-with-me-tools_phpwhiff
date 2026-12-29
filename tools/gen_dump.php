<?php // dumps phpcs token sets for the generator
require $argv[1].'/autoload.php'; new PHP_CodeSniffer\Util\Tokens();
$c=get_defined_constants(true); $names=[];
foreach(array_merge($c['tokenizer'],$c['user']??[]) as $k=>$v) if(strncmp($k,'T_',2)===0) $names[$k]=$v;
$r=new ReflectionClass('PHP_CodeSniffer\Util\Tokens'); $o=['names'=>$names,'sets'=>[]];
$by=[]; foreach($names as $k=>$v){ if($k!=='T_DOUBLE_COLON'||!isset($by[$v])) $by[$v]=$by[$v]??$k; } $by[T_DOUBLE_COLON]='T_DOUBLE_COLON';
foreach($r->getStaticProperties() as $k=>$v) if(is_array($v)&&$k!=='weightings'){ $l=[]; foreach($v as $a=>$b) $l[]=$by[$a]??('?'.$a); $o['sets'][$k]=$l; }
$t=new ReflectionClass('PHP_CodeSniffer\Tokenizers\PHP'); $d=$t->getDefaultProperties();
$kl=[]; foreach($d['knownLengths'] as $a=>$b) $kl[$by[$a]]=$b; $o['known']=$kl;
$so=[]; foreach($d['scopeOpeners'] as $a=>$b){ $x=$b; foreach(['start','end','with'] as $q){ $x[$q]=array_map(fn($z)=>$by[$z],array_keys($b[$q])); } $so[$by[$a]]=$x; } $o['scope']=$so;
$o['endscope']=array_map(fn($z)=>$by[$z],array_keys($d['endScopeTokens']));
echo json_encode($o,JSON_PRETTY_PRINT);
