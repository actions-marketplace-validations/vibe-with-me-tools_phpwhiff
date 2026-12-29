<?php

namespace App;

// phpcs:disable PSR1.Methods
class Quiet
{
    public function snake_case()
    {
        return 1 ;// phpcs:ignore
    }

    // phpcs:enable
    public function other_case()
    {
        $x=1; // phpcs:ignore PSR12.Operators.OperatorSpacing
        // phpcs:set Generic.Files.LineLength lineLimit 40
        return 'just about forty characters';
    }
}
