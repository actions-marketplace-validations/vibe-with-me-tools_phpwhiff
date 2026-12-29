<?php
enum Suit : string {
    case Hearts="H";
    public function label():string { return match($this) { self::Hearts=>"h", }; }
}
$f = fn($x)=>$x+1;
final readonly class P { public function __construct(private int|null $a, public readonly string $b="") {} }
