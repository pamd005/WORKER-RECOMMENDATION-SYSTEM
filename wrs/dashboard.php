<?php
session_start();
if (!isset($_SESSION['worker_id'])) {
    header("Location: login.php");
    exit;
}
include("header_worker.php");
?>
<div class="banner-area-two three">
    <div class="page-title-area title-bg-eight">
        <div class="d-table">
            <div class="d-table-cell">
                <div class="container">
                    <div class="banner-content text-center">
                        <h3>Dashboard</h3>
                        <?php if (isset($_GET['status']) && $_GET['status'] === 'success'): ?>
                            <h2 style="color:yellow;text-align:center">Login Successful...!!</h2>
                        <?php endif; ?>
                        <h1>Welcome to WRS..!!</h1>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
<?php include("footer.php"); ?>
