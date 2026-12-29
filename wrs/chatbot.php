<?php
header('Content-Type: application/json; charset=utf-8');
require_once('connection.php');

$raw = file_get_contents('php://input');
$data = json_decode($raw, true);
$message = '';
if (is_array($data) && isset($data['message'])) {
    $message = trim((string)$data['message']);
} elseif (isset($_POST['message'])) {
    $message = trim((string)$_POST['message']);
}

if ($message === '') {
    echo json_encode([
        'reply' => 'Hi! Ask me to find a worker (for example: "electrician in Kolhapur" or "plumber in Pune").',
        'workers' => [],
        'link' => null,
    ]);
    exit;
}

$lower = strtolower($message);

// Load categories and locations dynamically from DB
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

$matchedCat = null;
foreach ($categories as $cat) {
    if (strpos($lower, strtolower($cat['category_name'])) !== false) {
        $matchedCat = $cat;
        break;
    }
}

$matchedLoc = null;
foreach ($locations as $loc) {
    if (strpos($lower, strtolower($loc['location_name'])) !== false) {
        $matchedLoc = $loc;
        break;
    }
}

if ($matchedCat !== null || $matchedLoc !== null) {
    $sql = "SELECT w.name, w.mobile, w.work_experience, c.category_name, l.location_name
            FROM tbl_workers w
            LEFT JOIN tbl_category c ON c.category_id = w.work_category_id
            LEFT JOIN tbl_locations l ON l.location_id = w.location_id
            WHERE 1=1";
    $types = "";
    $params = [];
    $queryParts = [];

    if ($matchedCat !== null) {
        $sql .= " AND w.work_category_id = ?";
        $types .= "i";
        $params[] = (int)$matchedCat['category_id'];
        $queryParts[] = "category_id=" . (int)$matchedCat['category_id'];
    }
    if ($matchedLoc !== null) {
        $sql .= " AND w.location_id = ?";
        $types .= "i";
        $params[] = (int)$matchedLoc['location_id'];
        $queryParts[] = "location_id=" . (int)$matchedLoc['location_id'];
    }
    $sql .= " LIMIT 5";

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
        ($matchedCat ? $matchedCat['category_name'] . 's' : 'workers')
        . ($matchedLoc ? ' in ' . $matchedLoc['location_name'] : '')
    );

    $reply = count($workers) > 0
        ? "Here are the " . $desc . " I found:"
        : "Sorry, I couldn't find any " . $desc . " right now.";

    echo json_encode([
        'reply' => $reply,
        'workers' => $workers,
        'link' => 'worker_category.php?' . implode('&', $queryParts),
    ]);
    exit;
}

if (strpos($lower, 'register') !== false || strpos($lower, 'sign up') !== false || strpos($lower, 'join') !== false) {
    echo json_encode([
        'reply' => 'You can register as a worker using your name, mobile number, and password.',
        'workers' => [],
        'link' => 'reg.php',
    ]);
    exit;
}

if (strpos($lower, 'login') !== false || strpos($lower, 'sign in') !== false || strpos($lower, 'profile') !== false) {
    echo json_encode([
        'reply' => 'Workers can sign in with their mobile number and password to update their profile.',
        'workers' => [],
        'link' => 'login.php',
    ]);
    exit;
}

if (strpos($lower, 'categor') !== false || strpos($lower, 'service') !== false || strpos($lower, 'list') !== false) {
    $names = array_map(fn($c) => $c['category_name'], $categories);
    echo json_encode([
        'reply' => 'Available worker categories: ' . implode(', ', $names) . '.',
        'workers' => [],
        'link' => 'index.php',
    ]);
    exit;
}

$catNames = implode(', ', array_map(fn($c) => $c['category_name'], $categories));
$locNames = implode(', ', array_map(fn($l) => $l['location_name'], $locations));
echo json_encode([
    'reply' => "I can help you find workers! Try asking for a category ({$catNames}) or location ({$locNames}), e.g., \"electrician in Kolhapur\".",
    'workers' => [],
    'link' => null,
]);
?>
