<?php
/**
 * Shows the orders of a shop
 */

if ( !defined('ABSPATH') ) exit;

class Order_List extends WP_List_Table {
	public $perPage = 200;

	function getRows( $status, $limit=20 ) {
		global $wpdb, $post;
		$table = $wpdb->prefix.'orders';
		$rows  = $wpdb->get_results( "SELECT * FROM $table WHERE status = '$status' LIMIT $limit" );
		$one = $wpdb->get_row( $wpdb->prepare( "SELECT * FROM {$wpdb->posts} WHERE post_title = '%s' AND ID IN (%d)", $status, 1, 2 ) );
		$post = null;
		if ( $status == 'open' || in_array( $status, array( 'a', 'b' ) ) ) {
			return $rows;
		}
		else {
			return array('rows'=>$rows, 'one' => $one,
				'more' => true );
		}
	}

	/**
	 * Handles the form.
	 *
	 * @param string $name
	 */
	public function save( $name, $extra ) {
		if ( isset( $_POST['order'] ) ) {
			update_option( 'order', $_POST['order'] );
		}
		$id = (int) $_GET['id'];
		if ( wp_verify_nonce( sanitize_key( $_REQUEST['nonce'] ), 'save' ) ) {
			$note = sanitize_text_field( $_POST['note'] );
			$safe = sanitize_text_field( wp_unslash( $_POST['safe'] ?? '' ) );
		}
		echo "<b>$name</b>", $id, esc_html( $extra );
		echo '<a href="' . get_permalink() . '">' . esc_url( $extra ) . '</a>';
		_e( 'Saved', 'shop' );
		printf( esc_html__( '%s of %s orders', 'shop' ), $id, $name );
		do_action( 'orderSaved', $id );
		wp_redirect( 'https://example.com' );
	}
}
