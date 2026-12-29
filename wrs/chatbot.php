<?php
require_once('security.php');
header('Content-Type: application/json; charset=utf-8');
require_once('connection.php');

$raw = file_get_contents('php://input');
$data = json_decode($raw, true);
$message = '';
$context = [];

if (is_array($data)) {
    $message = trim((string)($data['message'] ?? ''));
    if (isset($data['context']) && is_array($data['context'])) {
        $context = $data['context'];
    }
} elseif (isset($_POST['message'])) {
    $message = trim((string)$_POST['message']);
}

if ($message === '') {
    echo json_encode([
        'reply' => 'Hi! Ask me to find a worker (e.g. "electrician in Kolhapur", "my tap is leaking", or "show all workers").',
        'workers' => [],
        'link' => null,
        'context' => $context,
    ]);
    exit;
}

$lower = strtolower($message);
$words = preg_split('/[^a-z0-9]+/', $lower, -1, PREG_SPLIT_NO_EMPTY) ?: [];

$categories = [];
$catRes = mysqli_query($con, "SELECT category_id, category_name FROM tbl_category");
while ($row = mysqli_fetch_assoc($catRes)) {
    $categories[] = $row;
}

$locations = [];
$locRes = mysqli_query($con, "SELECT location_id, location_name FROM tbl_locations");
while ($row = mysqli_fetch_assoc($locRes)) {
    $locations[] = $row;
}

$synonyms = [
    'electrician' => ['electric', 'electrition', 'wiring', 'wire', 'light', 'fan', 'switch', 'power', 'fuse', 'ac'],
    'plumber' => ['plumb', 'plumer', 'pipe', 'tap', 'leak', 'water', 'sink', 'bathroom', 'toilet', 'drain'],
    'carpenter' => ['carpent', 'wood', 'furniture', 'door', 'window', 'table', 'chair', 'cupboard', 'cabinet'],
    'housekeeper' => ['housekeep', 'clean', 'maid', 'servant', 'sweep', 'mop', 'wash', 'domestic', 'helper'],
    'painter' => ['paint', 'wall', 'whitewash', 'color', 'colour', 'brush'],
    'mechanic' => ['mechan', 'car', 'bike', 'vehicle', 'engine', 'garage', 'puncture', 'scooter', 'repair'],
];

function match_item_fuzzy(array $items, string $nameKey, string $lower, array $words, array $synonyms = []): ?array
{
    foreach ($items as $item) {
        $nameLower = strtolower($item[$nameKey]);
        if (strpos($lower, $nameLower) !== false) {
            return $item;
        }
        foreach ($synonyms[$nameLower] ?? [] as $syn) {
            if (strpos($lower, $syn) !== false) {
                return $item;
            }
        }
    }
    // Fuzzy fallback for typos (e.g. kolapur, plumer, electrition)
    foreach ($items as $item) {
        $nameLower = strtolower($item[$nameKey]);
        foreach ($words as $w) {
            if (strlen($w) >= 4 && levenshtein($w, $nameLower) <= 2) {
                return $item;
            }
        }
    }
    return null;
}

$matchedCat = match_item_fuzzy($categories, 'category_name', $lower, $words, $synonyms);
$matchedLoc = match_item_fuzzy($locations, 'location_name', $lower, $words);

$wantsAllWorkers = (
    strpos($lower, 'all worker') !== false ||
    strpos($lower, 'show worker') !== false ||
    strpos($lower, 'available worker') !== false ||
    strpos($lower, 'best worker') !== false ||
    strpos($lower, 'top worker') !== false ||
    strpos($lower, 'find worker') !== false ||
    $lower === 'workers'
);

// Carry over category if user follows up with just a location (e.g. "in Pune")
$effectiveCat = $matchedCat;
$effectiveLoc = $matchedLoc;
if ($effectiveCat === null && $effectiveLoc !== null && !empty($context['category_id'])) {
    foreach ($categories as $c) {
        if ((int)$c['category_id'] === (int)$context['category_id']) {
            $effectiveCat = $c;
            break;
        }
    }
}

if ($effectiveCat !== null || $effectiveLoc !== null || $wantsAllWorkers) {
    $sql = "SELECT w.name, w.mobile, w.work_experience, c.category_name, l.location_name
            FROM tbl_workers w
            LEFT JOIN tbl_category c ON c.category_id = w.work_category_id
            LEFT JOIN tbl_locations l ON l.location_id = w.location_id
            WHERE 1=1";
    $types = "";
    $params = [];
    $queryParts = [];

    if ($effectiveCat !== null) {
        $sql .= " AND w.work_category_id = ?";
        $types .= "i";
        $params[] = (int)$effectiveCat['category_id'];
        $queryParts[] = "category_id=" . (int)$effectiveCat['category_id'];
    }
    if ($effectiveLoc !== null) {
        $sql .= " AND w.location_id = ?";
        $types .= "i";
        $params[] = (int)$effectiveLoc['location_id'];
        $queryParts[] = "location_id=" . (int)$effectiveLoc['location_id'];
    }
    $sql .= " ORDER BY COALESCE(w.work_experience, 0) DESC LIMIT 6";

    $stmt = mysqli_prepare($con, $sql);
    if ($types !== "") {
        mysqli_stmt_bind_param($stmt, $types, ...$params);
    }
    mysqli_stmt_execute($stmt);
    $res = mysqli_stmt_get_result($stmt);

    $workers = [];
    while ($w = mysqli_fetch_assoc($res)) {
        $workers[] = [
            'name' => $w['name'],
            'mobile' => $w['mobile'],
            'category' => $w['category_name'] ?? 'Worker',
            'location' => $w['location_name'] ?? 'N/A',
            'experience' => (int)($w['work_experience'] ?? 0),
        ];
    }
    mysqli_stmt_close($stmt);

    $desc = trim(
        ($effectiveCat ? $effectiveCat['category_name'] . 's' : 'workers')
        . ($effectiveLoc ? ' in ' . $effectiveLoc['location_name'] : '')
    );

    if (count($workers) > 0) {
        $reply = "Here are the top " . $desc . " (sorted by experience):";
    } else {
        $reply = "No " . $desc . " found yet. Try another city or browse all categories.";
    }

    echo json_encode([
        'reply' => $reply,
        'workers' => $workers,
        'link' => 'worker_category.php' . (count($queryParts) > 0 ? '?' . implode('&', $queryParts) : ''),
        'context' => [
            'category_id' => $effectiveCat ? (int)$effectiveCat['category_id'] : null,
            'location_id' => $effectiveLoc ? (int)$effectiveLoc['location_id'] : null,
        ],
    ]);
    exit;
}

if (strpos($lower, 'register') !== false || strpos($lower, 'sign up') !== false || strpos($lower, 'join') !== false || strpos($lower, 'create account') !== false) {
    echo json_encode([
        'reply' => 'Workers can register in seconds using their name, mobile number, and password.',
        'workers' => [],
        'link' => 'reg.php',
        'context' => $context,
    ]);
    exit;
}

if (strpos($lower, 'login') !== false || strpos($lower, 'sign in') !== false || strpos($lower, 'profile') !== false) {
    echo json_encode([
        'reply' => 'Sign in with your registered mobile number and password to update your skills, location, or experience.',
        'workers' => [],
        'link' => 'login.php',
        'context' => $context,
    ]);
    exit;
}

if (strpos($lower, 'categor') !== false || strpos($lower, 'service') !== false || strpos($lower, 'skill') !== false) {
    $names = array_map(fn($c) => $c['category_name'], $categories);
    echo json_encode([
        'reply' => 'Available worker categories: ' . implode(', ', $names) . '. Ask for any of them with a city!',
        'workers' => [],
        'link' => 'index.php',
        'context' => $context,
    ]);
    exit;
}

if (strpos($lower, 'location') !== false || strpos($lower, 'city') !== false || strpos($lower, 'cities') !== false || strpos($lower, 'where') !== false) {
    $names = array_map(fn($l) => $l['location_name'], $locations);
    echo json_encode([
        'reply' => 'We currently have workers in: ' . implode(', ', $names) . '.',
        'workers' => [],
        'link' => 'index.php',
        'context' => $context,
    ]);
    exit;
}

if (strpos($lower, 'contact') !== false || strpos($lower, 'support') !== false || strpos($lower, 'phone') !== false) {
    echo json_encode([
        'reply' => 'You can reach our support team on the Contact page.',
        'workers' => [],
        'link' => 'contact.php',
        'context' => $context,
    ]);
    exit;
}

$catNames = implode(', ', array_map(fn($c) => $c['category_name'], $categories));
$locNames = implode(', ', array_map(fn($l) => $l['location_name'], $locations));
echo json_encode([
    'reply' => "I can help you find workers! Try:\n• \"electrician in Kolhapur\"\n• \"my pipe is leaking in Pune\"\n• \"show all workers\"\nCategories: {$catNames} | Cities: {$locNames}.",
    'workers' => [],
    'link' => null,
    'context' => $context,
]);
?>
