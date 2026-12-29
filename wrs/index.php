<?php
include("header.php");
include("connection.php");

$result = mysqli_query($con, "SELECT * FROM tbl_category");
$result1 = mysqli_query($con, "SELECT * FROM tbl_locations");
?>

<div class="page-title-area title-bg-eight wrs-hero">
    <div class="container">
        <div class="banner-content">
            <h1>Find Trusted Local Workers in Minutes</h1>
            <p>Browse skilled electricians, plumbers, carpenters, housekeepers, and more near your location.</p>
            <div class="wrs-hero-actions">
                <a class="common-btn banner-btn" href="login.php">Worker Login</a>
                <a class="common-btn banner-btn" href="reg.php">Register as Worker</a>
            </div>
        </div>
    </div>
</div>

<section class="wrs-search-section">
    <div class="container">
        <div class="section-title">
            <h2>Search Worker</h2>
            <p>Filter by skill category and city to find the right worker for your task.</p>
        </div>
        <div class="row justify-content-center">
            <div class="col-lg-10">
                <div class="wrs-search-box">
                    <form action="worker_category.php" method="GET">
                        <div class="row g-3 align-items-center">
                            <div class="col-md-5">
                                <select class="form-control" name="category_id">
                                    <option value="">All Worker Categories</option>
                                    <?php while ($row = mysqli_fetch_assoc($result)): ?>
                                        <option value="<?php echo (int)$row['category_id']; ?>">
                                            <?php echo htmlspecialchars($row['category_name'], ENT_QUOTES, 'UTF-8'); ?>
                                        </option>
                                    <?php endwhile; ?>
                                </select>
                            </div>
                            <div class="col-md-5">
                                <select class="form-control" name="location_id">
                                    <option value="">All Locations</option>
                                    <?php while ($row1 = mysqli_fetch_assoc($result1)): ?>
                                        <option value="<?php echo (int)$row1['location_id']; ?>">
                                            <?php echo htmlspecialchars($row1['location_name'], ENT_QUOTES, 'UTF-8'); ?>
                                        </option>
                                    <?php endwhile; ?>
                                </select>
                            </div>
                            <div class="col-md-2">
                                <button type="submit" class="btn wrs-search-btn">Search</button>
                            </div>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    </div>
</section>

<section class="team-area four pt-100 pb-70">
    <div class="container">
        <div class="section-title">
            <h2>Worker Categories</h2>
            <p>Select a category to view available workers.</p>
        </div>
        <div class="row">
            <?php
            $result2 = mysqli_query($con, "SELECT * FROM tbl_category");
            while ($row2 = mysqli_fetch_assoc($result2)):
            ?>
                <div class="col-sm-6 col-lg-4">
                    <a href="worker_category.php?category_id=<?php echo (int)$row2['category_id']; ?>">
                        <div class="wrs-category-card">
                            <div class="wrs-category-icon">
                                <i class="icofont-worker"></i>
                            </div>
                            <h3><?php echo htmlspecialchars($row2['category_name'], ENT_QUOTES, 'UTF-8'); ?></h3>
                            <span>View Workers &rarr;</span>
                        </div>
                    </a>
                </div>
            <?php endwhile; ?>
        </div>
    </div>
</section>

<?php include("footer.php"); ?>
