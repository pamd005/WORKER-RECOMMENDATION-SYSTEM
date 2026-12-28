<?php
session_start();
if (!isset($_SESSION['worker_id'])) {
    header("Location: login.php");
    exit;
}

require('connection.php');

$worker_id        = (int)$_SESSION['worker_id'];
$name             = trim($_POST['name'] ?? '');
$mobile           = trim($_POST['mobile'] ?? '');
$age              = (int)($_POST['age'] ?? 0);
$address          = trim($_POST['address'] ?? '');
$gender           = trim($_POST['gender'] ?? '');
$work_category_id = (int)($_POST['work_category_id'] ?? 0);
$location_id      = (int)($_POST['location_id'] ?? 0);
$work_experience  = (int)($_POST['work_experience'] ?? 0);

$stmt = mysqli_prepare(
    $con,
    "UPDATE tbl_workers
     SET name = ?, mobile = ?, age = ?, address = ?, gender = ?, work_category_id = ?, location_id = ?, work_experience = ?
     WHERE worker_id = ?"
);
mysqli_stmt_bind_param(
    $stmt,
    "ssissiiii",
    $name,
    $mobile,
    $age,
    $address,
    $gender,
    $work_category_id,
    $location_id,
    $work_experience,
    $worker_id
);
mysqli_stmt_execute($stmt);
mysqli_stmt_close($stmt);

header("Location: worker_profile.php?status=update");
exit;
?>
