<?php
$servername = getenv('DB_HOST') ?: 'localhost';
$username   = getenv('DB_USER') ?: 'root';
$password   = getenv('DB_PASS') !== false ? getenv('DB_PASS') : '';
$database   = getenv('DB_NAME') ?: 'wrs_mayu';
$port       = (int)(getenv('DB_PORT') ?: 3306);

$con = mysqli_connect($servername, $username, $password, $database, $port);
if (!$con) {
    die('Database connection failed: ' . mysqli_connect_error());
}
mysqli_set_charset($con, 'utf8mb4');
?>
