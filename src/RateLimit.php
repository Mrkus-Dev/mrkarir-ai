<?php
declare(strict_types=1);

/** Global fixed-window API quota. No IP addresses or credentials stored. */
final class RateLimit
{
    public static function consume(string $path, int $limit, ?int $now = null): array
    {
        if ($limit < 1 || $limit > 10000) throw new InvalidArgumentException('Invalid limit');
        $now ??= time();
        $window = intdiv($now, 60);
        $directory = dirname($path);
        if (!is_dir($directory) && !mkdir($directory, 0700, true) && !is_dir($directory)) throw new RuntimeException('Rate limit storage unavailable');
        $file = fopen($path, 'c+');
        if ($file === false) throw new RuntimeException('Rate limit storage unavailable');
        try {
            if (!flock($file, LOCK_EX)) throw new RuntimeException('Lock unavailable');
            $raw = stream_get_contents($file, 1024);
            if ($raw === false) throw new RuntimeException('Read failed');
            $previous = $raw === '' ? [] : json_decode($raw, true, 8, JSON_THROW_ON_ERROR);
            if (!is_array($previous)) throw new RuntimeException('Invalid quota state');
            $count = ($previous['window'] ?? null) === $window ? ($previous['count'] ?? 0) : 0;
            if (!is_int($count) || $count < 0) throw new RuntimeException('Invalid quota state');
            $allowed = $count < $limit;
            if ($allowed) {
                $encoded = json_encode(['window'=>$window, 'count'=>$count + 1], JSON_THROW_ON_ERROR);
                if (!rewind($file) || !ftruncate($file, 0) || fwrite($file, $encoded) !== strlen($encoded) || !fflush($file)) throw new RuntimeException('Write failed');
            }
            return ['allowed'=>$allowed, 'retry_after'=>60 - ($now % 60)];
        } finally {
            fclose($file);
        }
    }
}
