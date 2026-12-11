<?php
/**
 * Plugin Name: Reply Systems Knowledge Base
 * Description: Beitragstyp "knowledge" unter /knowledge/ für die englische Wissensbasis. Gibt Yoast-Felder und die Polylang-Sprache für den GitHub-Import per REST frei.
 * Version:     1.0.0
 * Author:      Infowhyse GmbH
 *
 * Installation: Datei nach wp-content/mu-plugins/ kopieren (Ordner ggf. anlegen).
 * Danach einmal Einstellungen > Permalinks > Speichern, damit /knowledge/ funktioniert.
 */

if (!defined('ABSPATH')) {
    exit;
}

const RS_KNOWLEDGE_TYPE = 'knowledge';

add_action('init', function () {
    if (post_type_exists(RS_KNOWLEDGE_TYPE)) {
        return;
    }

    register_post_type(RS_KNOWLEDGE_TYPE, [
        'labels' => [
            'name'          => 'Knowledge',
            'singular_name' => 'Knowledge article',
            'add_new_item'  => 'Add knowledge article',
            'edit_item'     => 'Edit knowledge article',
            'all_items'     => 'All knowledge articles',
            'menu_name'     => 'Knowledge',
        ],
        'public'          => true,
        'hierarchical'    => true,
        'show_in_rest'    => true,
        'rest_base'       => RS_KNOWLEDGE_TYPE,
        'has_archive'     => false,
        'rewrite'         => ['slug' => RS_KNOWLEDGE_TYPE, 'with_front' => false],
        'menu_position'   => 21,
        'menu_icon'       => 'dashicons-book-alt',
        'capability_type' => 'page',
        'map_meta_cap'    => true,
        'supports'        => ['title', 'editor', 'page-attributes', 'custom-fields', 'revisions', 'excerpt', 'thumbnail'],
    ]);

    // Yoast-Felder, die der Import setzt und anschließend prüft.
    foreach (['_yoast_wpseo_title', '_yoast_wpseo_metadesc', '_yoast_wpseo_focuskw'] as $key) {
        register_post_meta(RS_KNOWLEDGE_TYPE, $key, [
            'type'              => 'string',
            'single'            => true,
            'show_in_rest'      => true,
            'sanitize_callback' => 'sanitize_text_field',
            'auth_callback'     => function ($allowed, $meta_key, $post_id) {
                return current_user_can('edit_post', $post_id);
            },
        ]);
    }
});

// Polylang: Beitragstyp übersetzbar machen (erscheint dann auch unter Sprachen > Einstellungen).
add_filter('pll_get_post_types', function ($types, $is_settings) {
    $types[RS_KNOWLEDGE_TYPE] = RS_KNOWLEDGE_TYPE;
    return $types;
}, 10, 2);

// Polylang Free hat keine REST-Unterstützung: Sprache als eigenes Feld "pll_lang" lesen und setzen.
add_action('rest_api_init', function () {
    register_rest_field(RS_KNOWLEDGE_TYPE, 'pll_lang', [
        'get_callback' => function ($post) {
            if (!function_exists('pll_get_post_language')) {
                return null;
            }
            $lang = pll_get_post_language((int) $post['id'], 'slug');
            return $lang ?: null;
        },
        'update_callback' => function ($value, $post) {
            if (!function_exists('pll_set_post_language') || !function_exists('pll_languages_list')) {
                return new WP_Error('rs_pll_missing', 'Polylang ist nicht aktiv.', ['status' => 500]);
            }
            if (!current_user_can('edit_post', $post->ID)) {
                return new WP_Error('rs_pll_forbidden', 'Keine Berechtigung.', ['status' => 403]);
            }
            $languages = pll_languages_list(['fields' => 'slug']);
            if (!in_array($value, $languages, true)) {
                return new WP_Error('rs_pll_invalid', 'Unbekannte Sprache: ' . $value, ['status' => 400]);
            }
            pll_set_post_language($post->ID, $value);
            return true;
        },
        'schema' => [
            'description' => 'Polylang-Sprache (Slug, z. B. en)',
            'type'        => 'string',
            'context'     => ['view', 'edit'],
        ],
    ]);
});
