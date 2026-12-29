<?php include("header.php"); ?>

<section class="wrs-auth-section">
    <div class="container">
        <div class="row justify-content-center">
            <div class="col-md-7 col-lg-5">
                <div class="wrs-panel">
                    <h2 class="text-center">Worker Login</h2>
                    <p class="text-center text-muted mb-4">Sign in with your registered mobile number.</p>

                    <?php if (isset($_GET['status']) && $_GET['status'] === 'failed'): ?>
                        <div class="alert alert-danger" role="alert">
                            Wrong mobile number or password. Please try again.
                        </div>
                    <?php elseif (isset($_GET['status']) && $_GET['status'] === 'rate_limited'): ?>
                        <div class="alert alert-warning" role="alert">
                            Too many failed login attempts. Please wait a few minutes and try again.
                        </div>
                    <?php elseif (isset($_GET['status']) && $_GET['status'] === 'csrf'): ?>
                        <div class="alert alert-danger" role="alert">
                            Invalid or expired form token. Please try again.
                        </div>
                    <?php elseif (isset($_GET['registered'])): ?>
                        <div class="alert alert-success" role="alert">
                            Registration successful! Please sign in.
                        </div>
                    <?php endif; ?>

                    <form action="check_login.php" method="post">
                        <?php echo csrf_field(); ?>
                        <div class="form-group">
                            <label for="mobile">Mobile Number</label>
                            <input type="text" class="form-control" id="mobile" name="mobile" placeholder="Enter mobile number" required>
                        </div>
                        <div class="form-group">
                            <label for="password">Password</label>
                            <input type="password" class="form-control" id="password" name="password" placeholder="Enter password" required>
                        </div>
                        <button type="submit" class="btn wrs-btn-primary w-100 mt-2">Login</button>
                    </form>

                    <div class="text-center mt-4">
                        <span class="text-muted">New user?</span>
                        <a href="reg.php" style="color: #ff6015; font-weight: 600;">Register Now</a>
                    </div>
                </div>
            </div>
        </div>
    </div>
</section>

<?php include("footer.php"); ?>
