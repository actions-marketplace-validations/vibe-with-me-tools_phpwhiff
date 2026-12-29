<?php
namespace Shop;
use Shop\Tax\Rate as R;
use \Shop\Tax\Table;

abstract class cart extends Base implements \Countable,Loggable{
	use Dated;
    var $items = [], $total;
    const LIMIT = 10;
    public static $Shared=NULL;

    function Add_item( $item,$count=1 , array $options = array() ):?int{
        if($count>self::LIMIT){ return NULL; }
        else if ($item) {
            $this -> items[]=$item;
        }
        for($i=0;$i<$count;$i++) $this->total+=$item->price;
        foreach($options as $k=>$v){
            echo $k ;
        }

    }

    static public final function build() { return new self; }
}
