<?php
/**
 * Plugin Name: Sample
 * Text Domain: sample
 *
 * @package Sample
 */

add_action( 'init', function() {
	register_post_type( 'a_very_long_post_type_name', array( 'public' => true ) );
	register_post_type( 'wp_thing', [] );
	wp_enqueue_script( 'sample', 'https://example.com/a.js' );
	add_menu_page( 'A', 'A', 'administrator', 'a' );
	wp_schedule_event( time(), 'often', 'x' );
} );

add_filter( 'cron_schedules', 'sample_often' );

function sample_often( $schedules ) {
	$schedules['often'] = array(
		'interval' => 5 * MINUTE_IN_SECONDS,
		'display' => __( 'Often' ),
		'x'      => 1,
	);
	return $schedules;
}

function sample_misc( $string, $class = NULL ) {
	extract( $string );
	$a = @file_get_contents( 'https://example.com' );
	$b = json_encode( $a );
	$c = date( 'Y-m-d', current_time( 'timestamp' ) );
	$d = parse_url( $a );
	$e = strip_tags( $b );
	$f = rand( 1, 3 );
	$g = base64_decode( $b );
	error_log( print_r( $a, true ) );
	ini_set( 'display_errors', 0 );
	query_posts( 'x' );
	$q = new WP_Query( array( 'posts_per_page' => 500, 'meta_key' => 'x', 'tax_query' => [] ) );
	if ( $a = $b ) {
		$i ++;
	}
	if ( strpos( $a, $b ) === FALSE and ! $c )
		$h = (integer)$a;
	while ( $row = next( $b ) ) :
		$array[$row] = $array[ 'x' ];
	endwhile;
	$list = $a ?: $b;
	$text = _n( '%d item', 'items', $a );
	$other = __( "Hello $a", 'sample' );
	$html = <<<EOT
<script src="x.js"></script>
EOT;
	return ( $a == $b ) ? 'yes' : dirname( dirname( __FILE__ ) );
}

?>
<script type="text/javascript" src="<?php echo $x ?>"></script>
<?php
get_bloginfo( 'siteurl' );
the_post();
like_escape( $a );
unset ( $a );
