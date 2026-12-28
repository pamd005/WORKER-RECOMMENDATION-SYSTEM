<?php
include("header.php");
include("connection.php");

$category_id = isset($_GET['category_id']) && $_GET['category_id'] !== '' ? (int)$_GET['category_id'] : 0;
$location_id = isset($_GET['location_id']) && $_GET['location_id'] !== '' ? (int)$_GET['location_id'] : 0;

$sql = "SELECT w.*, l.location_name AS lname
        FROM tbl_workers w
        LEFT JOIN tbl_locations l ON l.location_id = w.location_id
        WHERE 1=1";
$types = "";
$params = [];

if ($category_id > 0) {
    $sql .= " AND w.work_category_id = ?";
    $types .= "i";
    $params[] = $category_id;
}
if ($location_id > 0) {
    $sql .= " AND w.location_id = ?";
    $types .= "i";
    $params[] = $location_id;
}

$stmt = mysqli_prepare($con, $sql);
if ($types !== "") {
    mysqli_stmt_bind_param($stmt, $types, ...$params);
}
mysqli_stmt_execute($stmt);
$result1 = mysqli_stmt_get_result($stmt);

$categoryTitle = "All Workers";
if ($category_id > 0) {
    $catStmt = mysqli_prepare($con, "SELECT category_name FROM tbl_category WHERE category_id = ?");
    mysqli_stmt_bind_param($catStmt, "i", $category_id);
    mysqli_stmt_execute($catStmt);
    $catRes = mysqli_stmt_get_result($catStmt);
    if ($catRow = mysqli_fetch_row($catRes)) {
        $categoryTitle = $catRow[0];
    }
    mysqli_stmt_close($catStmt);
}
?>

<div class="page-title-area title-bg-one">
    <div class="d-table">
        <div class="d-table-cell">
            <div class="container">
                <div class="title-item">
                    <h2><?php echo htmlspecialchars($categoryTitle, ENT_QUOTES, 'UTF-8'); ?></h2>
                    <ul>
                        <li><a href="index.php">Home</a></li>
                        <li><span>Worker Category</span></li>
                    </ul>
                </div>
            </div>
        </div>
    </div>
</div>

<section class="team-area four pt-100 pb-70">
    <div class="container">
        <div class="row text-center">
            <?php if (mysqli_num_rows($result1) > 0): ?>
                <?php while ($row = mysqli_fetch_assoc($result1)): ?>
                    <div class="col-sm-3 col-lg-3">
                        <div class="team-item">
                            <div class="bottom">
                                <h3><?php echo htmlspecialchars((string)$row['name'], ENT_QUOTES, 'UTF-8'); ?></h3>
                                <span>Mobile- <?php echo htmlspecialchars((string)$row['mobile'], ENT_QUOTES, 'UTF-8'); ?></span>
                                <span>Gender- <?php echo htmlspecialchars((string)($row['gender'] ?? 'N/A'), ENT_QUOTES, 'UTF-8'); ?></span>
                                <span>Address- <?php echo htmlspecialchars((string)($row['address'] ?? 'N/A'), ENT_QUOTES, 'UTF-8'); ?></span>
                                <span>Location- <?php echo htmlspecialchars((string)($row['lname'] ?? 'N/A'), ENT_QUOTES, 'UTF-8'); ?></span>
                                <span>Years of Experience - <?php echo htmlspecialchars((string)($row['work_experience'] ?? '0'), ENT_QUOTES, 'UTF-8'); ?></span>
                            </div>
                        </div>
                    </div>
                <?php endwhile; ?>
            <?php else: ?>
                <h2>No Worker Found..</h2>
            <?php endif; ?>
        </div>
    </div>
</section>

<?php
mysqli_stmt_close($stmt);
include("footer.php");
?>
