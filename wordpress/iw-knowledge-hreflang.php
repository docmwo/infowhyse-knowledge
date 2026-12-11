<?php
/**
 * Plugin Name: Infowhyse Knowledge hreflang
 * Description: Verknüpft die deutsche Wissensbasis (infowhyse.com/wissen/) und die englische (replysystems.com/knowledge/) über hreflang-Tags. Der GitHub-Import schreibt die Gegen-URL in das Feld _iw_alternate_url.
 * Version:     1.0.0
 * Author:      Infowhyse GmbH
 *
 * Installation: auf replysystems.com UND (optional) auf infowhyse.com nach wp-content/mu-plugins/ kopieren.
 * Auf infowhyse.com den Import danach mit IW_ALTERNATES=1 ausführen (siehe docs/replysystems-setup.md).
 */

if (!defined('ABSPATH')) {
    exit;
}

/** Beitragstyp => Sprache der Seite und Sprache der Gegenseite */
function iw_knowledge_hreflang_types() {
    return [
        'knowledge' => ['self' => 'en', 'other' => 'de'], // replysystems.com
        'wissen'    => ['self' => 'de', 'other' => 'en'], // infowhyse.com
    ];
}

/** Nur Links auf die eigenen Domains zulassen. */
function iw_knowledge_hreflang_allowed($url) {
    $host = wp_parse_url($url, PHP_URL_HOST);
    return in_array($host, ['www.infowhyse.com', 'www.replysystems.com'], true)
        && wp_parse_url($url, PHP_URL_SCHEME) === 'https';
}

add_action('init', function () {
    foreach (array_keys(iw_knowledge_hreflang_types()) as $type) {
        register_post_meta($type, '_iw_alternate_url', [
            'type'              => 'string',
            'single'            => true,
            'show_in_rest'      => true,
            'sanitize_callback' => function ($value) {
                $value = esc_url_raw(trim((string) $value));
                return iw_knowledge_hreflang_allowed($value) ? $value : '';
            },
            'auth_callback'     => function ($allowed, $meta_key, $post_id) {
                return current_user_can('edit_post', $post_id);
            },
        ]);
    }
}, 20);

add_action('wp_head', function () {
    if (!is_singular()) {
        return;
    }
    $post  = get_queried_object();
    $types = iw_knowledge_hreflang_types();
    if (!$post || !isset($types[$post->post_type]) || $post->post_status !== 'publish') {
        return;
    }
    $other = get_post_meta($post->ID, '_iw_alternate_url', true);
    if (!$other || !iw_knowledge_hreflang_allowed($other)) {
        return;
    }
    $self = get_permalink($post);
    $lang = $types[$post->post_type];
    printf("<link rel=\"alternate\" hreflang=\"%s\" href=\"%s\" />\n", esc_attr($lang['self']), esc_url($self));
    printf("<link rel=\"alternate\" hreflang=\"%s\" href=\"%s\" />\n", esc_attr($lang['other']), esc_url($other));
}, 5);
