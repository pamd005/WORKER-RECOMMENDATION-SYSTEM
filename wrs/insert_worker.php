<?php
require_once("security.php");
require_once("connection.php");

if (!verify_csrf_token($_POST['csrf_token'] ?? null)) {
    header("Location: reg.php?status=invalid");
    exit;
}

$name = trim($_POST['name'] ?? '');
$mobile = trim($_POST['mobile'] ?? '');
$password = $_POST['password'] ?? '';

if ($name === '' || !is_valid_mobile($mobile) || strlen($password) < 6) {
    header("Location: reg.php?status=invalid");
    exit;
}

$stmt = mysqli_prepare($con, "SELECT worker_id FROM tbl_workers WHERE mobile = ?");
mysqli_stmt_bind_param($stmt, "s", $mobile);
mysqli_stmt_execute($stmt);
mysqli_stmt_store_result($stmt);
$exists = mysqli_stmt_num_rows($stmt) > 0;
mysqli_stmt_close($stmt);

if ($exists) {
    header("Location: reg.php?status=failed");
    exit;
}

$hashedPassword = password_hash($password, PASSWORD_DEFAULT);
$ins = mysqli_prepare($con, "INSERT INTO tbl_workers (name, mobile, password) VALUES (?, ?, ?)");
mysqli_stmt_bind_param($ins, "sss", $name, $mobile, $hashedPassword);
mysqli_stmt_execute($ins);
mysqli_stmt_close($ins);

header("Location: login.php?registered=1");
exit;
?>
