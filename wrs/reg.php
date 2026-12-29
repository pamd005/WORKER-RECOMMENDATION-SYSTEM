<?php include("header.php"); ?>

<section class="wrs-auth-section">
    <div class="container">
        <div class="row justify-content-center">
            <div class="col-md-7 col-lg-5">
                <div class="wrs-panel">
                    <h2 class="text-center">Worker Registration</h2>
                    <p class="text-center text-muted mb-4">Create an account to list your skills and location.</p>

                    <?php if (isset($_GET['status']) && $_GET['status'] === 'failed'): ?>
                        <div class="alert alert-danger" role="alert">
                            User already exists. Please try another mobile number.
                        </div>
                    <?php elseif (isset($_GET['status']) && $_GET['status'] === 'invalid'): ?>
                        <div class="alert alert-warning" role="alert">
                            Please fill in all required fields.
                        </div>
                    <?php endif; ?>

                    <form action="insert_worker.php" method="post" onsubmit="return confirm_pass();">
                        <?php echo csrf_field(); ?>
                        <div class="form-group">
                            <label for="name">Full Name</label>
                            <input type="text" class="form-control" id="name" name="name" placeholder="Enter your full name" required>
                        </div>
                        <div class="form-group">
                            <label for="mobile">Mobile Number</label>
                            <input type="text" class="form-control" id="mobile" name="mobile" placeholder="Enter mobile number" required>
                        </div>
                        <div class="form-group">
                            <label for="password">Password</label>
                            <input type="password" class="form-control" id="password" name="password" placeholder="Create password" required>
                        </div>
                        <div class="form-group">
                            <label for="confirm_password">Confirm Password</label>
                            <input type="password" class="form-control" id="confirm_password" placeholder="Re-enter password" required>
                        </div>
                        <button type="submit" name="save" class="btn wrs-btn-primary w-100 mt-2">Register</button>
                    </form>

                    <div class="text-center mt-4">
                        <span class="text-muted">Already have an account?</span>
                        <a href="login.php" style="color: #ff6015; font-weight: 600;">Login Now</a>
                    </div>
                </div>
            </div>
        </div>
    </div>
</section>

<script>
    function confirm_pass() {
        var pass = document.getElementById('password').value;
        var confirmPass = document.getElementById('confirm_password').value;
        if (pass !== confirmPass) {
            alert("Password does not match");
            return false;
        }
        return true;
    }
</script>

<?php include("footer.php"); ?>
