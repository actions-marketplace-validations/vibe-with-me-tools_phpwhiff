<?php

declare(strict_types=1);
namespace App\Http;

use App\Models\User;
use function strlen;

class Controller
{
    public function index(
        Request $request,
        ?User $user = null
    ): array
    {
        $x = $request->input( 'q' , 'default');
        $list = array_map(function($row) use($user) {
            return (int)$row->id;
        }, $x);
        return $this->render('users', [
            'a' => $x,
        ], $list,
            true);
    }
}
