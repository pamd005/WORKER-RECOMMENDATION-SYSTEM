<?php
require_once("security.php");
require_once("connection.php");

if (!verify_csrf_token($_POST['csrf_token'] ?? null)) {
    header("Location: login.php?status=csrf");
    exit;
}

if (!check_login_rate_limit()) {
    header("Location: login.php?status=rate_limited");
    exit;
}

$mobile = trim($_POST['mobile'] ?? '');
$password = $_POST['password'] ?? '';

if ($mobile === '' || $password === '') {
    record_failed_login();
    header("Location: login.php?status=failed");
    exit;
}

$stmt = mysqli_prepare($con, "SELECT worker_id, password FROM tbl_workers WHERE mobile = ?");
mysqli_stmt_bind_param($stmt, "s", $mobile);
mysqli_stmt_execute($stmt);
$result = mysqli_stmt_get_result($stmt);
$row = mysqli_fetch_assoc($result);
mysqli_stmt_close($stmt);

$valid = false;
if ($row) {
    if (password_verify($password, $row['password'])) {
        $valid = true;
    } elseif (hash_equals($row['password'], $password)) {
        $valid = true;
        $newHash = password_hash($password, PASSWORD_DEFAULT);
        $upd = mysqli_prepare($con, "UPDATE tbl_workers SET password = ? WHERE worker_id = ?");
        mysqli_stmt_bind_param($upd, "si", $newHash, $row['worker_id']);
        mysqli_stmt_execute($upd);
        mysqli_stmt_close($upd);
    }
}

if ($valid) {
    clear_login_attempts();
    session_regenerate_id(true);
    $_SESSION["worker_id"] = (int)$row['worker_id'];
    header("Location: dashboard.php?status=success");
    exit;
}

record_failed_login();
header("Location: login.php?status=failed");
exit;
?>
