<?php
declare(strict_types=1);
require dirname(__DIR__) . '/src/RateLimit.php';
$file = tempnam(sys_get_temp_dir(), 'karirquota-');
if ($file === false) exit(1);
try {
    if (!RateLimit::consume($file,2,120)['allowed']) throw new RuntimeException('first');
    if (!RateLimit::consume($file,2,121)['allowed']) throw new RuntimeException('second');
    $blocked = RateLimit::consume($file,2,125);
    if ($blocked['allowed'] || $blocked['retry_after'] !== 55) throw new RuntimeException('limit');
    if (!RateLimit::consume($file,2,180)['allowed']) throw new RuntimeException('reset');
    echo "PASS: fixed window limit\n";
} finally { unlink($file); }
