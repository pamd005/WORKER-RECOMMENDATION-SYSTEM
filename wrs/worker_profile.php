<?php
session_start();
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

<style type="text/css">
.r {
    width: 20px;
    height: 20px;
}
</style>

<br><br><br><br><br><br><br>
<div class="row">
    <?php if (isset($_GET['status']) && $_GET['status'] === 'update'): ?>
        <h2 style="color:red;text-align:center">Profile Updated...</h2><br><br>
    <?php endif; ?>
    <div class="col-lg-4"></div>

    <div class="col-lg-4">
        <h1 class="text-center">Worker Profile</h1>
        <hr>
        <form action="update_profile.php" method="post">
            <div class="form-group">
                <label for="worker_id">Worker Id:</label>
                <input type="text" class="form-control" id="worker_id" name="worker_id" value="<?php echo $worker_id; ?>" readonly>
            </div><br>

            <div class="form-group">
                <label for="name">Name:</label>
                <input type="text" class="form-control" id="name" name="name" value="<?php echo htmlspecialchars((string)$name, ENT_QUOTES, 'UTF-8'); ?>" required>
            </div><br>

            <div class="form-group">
                <label for="mobile">Mobile:</label>
                <input type="number" class="form-control" id="mobile" name="mobile" value="<?php echo htmlspecialchars((string)$mobile, ENT_QUOTES, 'UTF-8'); ?>" required>
            </div><br>

            <div class="form-group">
                <label>Gender:</label> &nbsp;
                <input type="radio" id="male" class="r" name="gender" value="Male" <?php echo $gender === "Male" ? 'checked' : ''; ?>> Male &nbsp;&nbsp;
                <input type="radio" id="female" class="r" name="gender" value="Female" <?php echo $gender === "Female" ? 'checked' : ''; ?>> Female
            </div><br>

            <div class="form-group">
                <label for="age">Age:</label>
                <input type="number" class="form-control" id="age" name="age" value="<?php echo htmlspecialchars((string)$age, ENT_QUOTES, 'UTF-8'); ?>" required>
            </div><br>

            <div class="form-group">
                <label for="address">Address:</label>
                <input type="text" class="form-control" id="address" name="address" value="<?php echo htmlspecialchars((string)$address, ENT_QUOTES, 'UTF-8'); ?>" required>
            </div><br>

            <div class="form-group">
                <div class="row">
                    <div class="col-lg-4">
                        <label>Work Category:</label>
                    </div>
                    <div class="col-lg-4">
                        <select class="form-control" name="work_category_id" required>
                            <?php while ($cat = mysqli_fetch_assoc($result1)): ?>
                                <option value="<?php echo (int)$cat['category_id']; ?>" <?php echo ((int)$cat['category_id'] === (int)$work_category_id) ? 'selected' : ''; ?>>
                                    <?php echo htmlspecialchars($cat['category_name'], ENT_QUOTES, 'UTF-8'); ?>
                                </option>
                            <?php endwhile; ?>
                        </select>
                    </div>
                </div>
            </div><br><br>

            <div class="form-group">
                <div class="row">
                    <div class="col-lg-4">
                        <label>Work Location:</label>
                    </div>
                    <div class="col-lg-4">
                        <select class="form-control" name="location_id" required>
                            <?php while ($loc = mysqli_fetch_assoc($result2)): ?>
                                <option value="<?php echo (int)$loc['location_id']; ?>" <?php echo ((int)$loc['location_id'] === (int)$location_id) ? 'selected' : ''; ?>>
                                    <?php echo htmlspecialchars($loc['location_name'], ENT_QUOTES, 'UTF-8'); ?>
                                </option>
                            <?php endwhile; ?>
                        </select>
                    </div>
                </div>
            </div><br>

            <div class="form-group">
                <label for="work_experience">Work Experience: (In Years)</label>
                <input type="number" class="form-control" id="work_experience" name="work_experience" value="<?php echo htmlspecialchars((string)$work_experience, ENT_QUOTES, 'UTF-8'); ?>" required>
            </div><br>

            <button type="submit" class="btn btn-primary">Update</button>
        </form>
    </div>
    <div class="col-lg-4"></div>
</div>
<br><br>
<?php include("footer.php"); ?>
