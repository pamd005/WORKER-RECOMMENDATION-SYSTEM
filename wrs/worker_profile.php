<?php
require_once("security.php");
if (!isset($_SESSION['worker_id'])) {
    header("Location: login.php");
    exit;
}

include("header_worker.php");
include("connection.php");

$worker_id = (int)$_SESSION['worker_id'];

$stmt = mysqli_prepare($con, "SELECT * FROM tbl_workers WHERE worker_id = ?");
mysqli_stmt_bind_param($stmt, "i", $worker_id);
mysqli_stmt_execute($stmt);
$result = mysqli_stmt_get_result($stmt);
$row = mysqli_fetch_assoc($result);
mysqli_stmt_close($stmt);

if (!$row) {
    header("Location: logout.php");
    exit;
}

$name = $row['name'] ?? '';
$mobile = $row['mobile'] ?? '';
$age = $row['age'] ?? '';
$gender = $row['gender'] ?? '';
$address = $row['address'] ?? '';
$work_category_id = $row['work_category_id'] ?? '';
$location_id = $row['location_id'] ?? '';
$work_experience = $row['work_experience'] ?? '';

$result1 = mysqli_query($con, "SELECT * FROM tbl_category");
$result2 = mysqli_query($con, "SELECT * FROM tbl_locations");
?>

<section class="wrs-profile-section">
    <div class="container">
        <div class="row justify-content-center">
            <div class="col-md-8 col-lg-6">
                <div class="wrs-panel">
                    <h2 class="text-center">Worker Profile</h2>
                    <p class="text-center text-muted mb-4">Keep your details up to date so citizens can reach you.</p>

                    <?php if (isset($_GET['status']) && $_GET['status'] === 'update'): ?>
                        <div class="alert alert-success" role="alert">
                            Profile updated successfully.
                        </div>
                    <?php endif; ?>

                    <form action="update_profile.php" method="post">
                        <?php echo csrf_field(); ?>
                        <div class="form-group">
                            <label for="worker_id">Worker ID</label>
                            <input type="text" class="form-control" id="worker_id" name="worker_id" value="<?php echo $worker_id; ?>" readonly>
                        </div>

                        <div class="form-group">
                            <label for="name">Name</label>
                            <input type="text" class="form-control" id="name" name="name" value="<?php echo htmlspecialchars((string)$name, ENT_QUOTES, 'UTF-8'); ?>" required>
                        </div>

                        <div class="form-group">
                            <label for="mobile">Mobile</label>
                            <input type="text" class="form-control" id="mobile" name="mobile" value="<?php echo htmlspecialchars((string)$mobile, ENT_QUOTES, 'UTF-8'); ?>" required>
                        </div>

                        <div class="form-group">
                            <label>Gender</label>
                            <div class="d-flex gap-4 pt-1">
                                <label class="fw-normal d-flex align-items-center gap-2">
                                    <input type="radio" id="male" name="gender" value="Male" <?php echo $gender === "Male" ? 'checked' : ''; ?>> Male
                                </label>
                                <label class="fw-normal d-flex align-items-center gap-2">
                                    <input type="radio" id="female" name="gender" value="Female" <?php echo $gender === "Female" ? 'checked' : ''; ?>> Female
                                </label>
                            </div>
                        </div>

                        <div class="row">
                            <div class="col-sm-6">
                                <div class="form-group">
                                    <label for="age">Age</label>
                                    <input type="number" class="form-control" id="age" name="age" value="<?php echo htmlspecialchars((string)$age, ENT_QUOTES, 'UTF-8'); ?>" required>
                                </div>
                            </div>
                            <div class="col-sm-6">
                                <div class="form-group">
                                    <label for="work_experience">Experience (Years)</label>
                                    <input type="number" class="form-control" id="work_experience" name="work_experience" value="<?php echo htmlspecialchars((string)$work_experience, ENT_QUOTES, 'UTF-8'); ?>" required>
                                </div>
                            </div>
                        </div>

                        <div class="form-group">
                            <label for="address">Address</label>
                            <input type="text" class="form-control" id="address" name="address" value="<?php echo htmlspecialchars((string)$address, ENT_QUOTES, 'UTF-8'); ?>" required>
                        </div>

                        <div class="row">
                            <div class="col-sm-6">
                                <div class="form-group">
                                    <label for="work_category_id">Work Category</label>
                                    <select class="form-control" id="work_category_id" name="work_category_id" required>
                                        <?php while ($cat = mysqli_fetch_assoc($result1)): ?>
                                            <option value="<?php echo (int)$cat['category_id']; ?>" <?php echo ((int)$cat['category_id'] === (int)$work_category_id) ? 'selected' : ''; ?>>
                                                <?php echo htmlspecialchars($cat['category_name'], ENT_QUOTES, 'UTF-8'); ?>
                                            </option>
                                        <?php endwhile; ?>
                                    </select>
                                </div>
                            </div>
                            <div class="col-sm-6">
                                <div class="form-group">
                                    <label for="location_id">Work Location</label>
                                    <select class="form-control" id="location_id" name="location_id" required>
                                        <?php while ($loc = mysqli_fetch_assoc($result2)): ?>
                                            <option value="<?php echo (int)$loc['location_id']; ?>" <?php echo ((int)$loc['location_id'] === (int)$location_id) ? 'selected' : ''; ?>>
                                                <?php echo htmlspecialchars($loc['location_name'], ENT_QUOTES, 'UTF-8'); ?>
                                            </option>
                                        <?php endwhile; ?>
                                    </select>
                                </div>
                            </div>
                        </div>

                        <button type="submit" class="btn wrs-btn-primary w-100 mt-2">Save Profile</button>
                    </form>
                </div>
            </div>
        </div>
    </div>
</section>

<?php include("footer.php"); ?>
