<?php
declare(strict_types=1);

$programData = getenv('ProgramData') ?: 'C:\\ProgramData';
$stateCandidates = [
    '/var/lib/linux_mfa/state.json',
    $programData . '\\LinuxMFA\\state.json',
];
$stateFile = '';

$normalizedCandidates = [];
foreach ($stateCandidates as $candidate) {
    $normalizedCandidates[] = $candidate;
    $normalizedCandidates[] = str_replace('\\', '/', $candidate);
}

foreach ($normalizedCandidates as $candidate) {
    if (is_readable($candidate)) {
        $stateFile = $candidate;
        break;
    }
}
$data = [
    'status' => 'unknown',
    'last_attempt_ok' => null,
    'last_failure_reason' => '',
    'login_counter' => 0,
    'last_updated' => '',
];

if ($stateFile !== '' && is_readable($stateFile)) {
    $raw = file_get_contents($stateFile);
    if ($raw !== false) {
        $decoded = json_decode($raw, true);
        if (is_array($decoded)) {
            $data = array_merge($data, $decoded);
            $data['status'] = ($decoded['last_attempt_ok'] ?? null) ? 'ok' : 'attention';
            $data['state_file'] = $stateFile;
        }
    }
}

header('Content-Type: application/json; charset=utf-8');
echo json_encode($data, JSON_PRETTY_PRINT);
