<?php

declare(strict_types=1);

require dirname(__DIR__) . '/src/bootstrap.php';

$pdo = new PDO('sqlite::memory:', null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
$pdo->exec('PRAGMA foreign_keys = ON');
$pdo->exec((string) file_get_contents(PROJECT_ROOT . '/database/schema.sql'));
$pdo->exec((string) file_get_contents(PROJECT_ROOT . '/database/seed.sql'));
$repository = new JobRepository($pdo);

$checks = [
    'seed menghasilkan lowongan' => $repository->count('', '', false) >= 3,
    'filter remote bekerja' => $repository->count('', '', true) >= 2,
    'pencarian bekerja' => $repository->count('Developer', '', false) >= 1,
    'detail ditemukan' => $repository->find(1) !== null,
    'ID tidak ada menghasilkan null' => $repository->find(999999) === null,
    'Sumber demo bukan sumber resmi' => (int) $pdo->query('SELECT is_official FROM sources LIMIT 1')->fetchColumn() === 0,
];

$failed = 0;
foreach ($checks as $name => $passed) {
    echo ($passed ? 'PASS' : 'FAIL') . " - {$name}\n";
    $failed += $passed ? 0 : 1;
}

exit($failed === 0 ? 0 : 1);
