<?php

declare(strict_types=1);

define('PROJECT_ROOT', dirname(__DIR__));

require_once PROJECT_ROOT . '/src/Config.php';
require_once PROJECT_ROOT . '/src/Database.php';
require_once PROJECT_ROOT . '/src/JobRepository.php';
require_once PROJECT_ROOT . '/src/RateLimit.php';

Config::load(PROJECT_ROOT);

function h(mixed $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function excerpt(mixed $value, int $limit = 170): string
{
    $text = (string) $value;
    if (function_exists('mb_strimwidth')) {
        return mb_strimwidth($text, 0, $limit, '…', 'UTF-8');
    }

    return strlen($text) > $limit ? substr($text, 0, $limit - 3) . '...' : $text;
}

function queryText(string $key): string
{
    $value = $_GET[$key] ?? '';
    return is_string($value) ? substr(trim($value), 0, 200) : '';
}

function safeApplyUrl(mixed $value): ?string
{
    if (!is_string($value) || filter_var($value, FILTER_VALIDATE_URL) === false) return null;
    $parts = parse_url($value);
    if (($parts['scheme'] ?? '') !== 'https' || empty($parts['host']) || isset($parts['user']) || isset($parts['pass'])) return null;
    return $value;
}
