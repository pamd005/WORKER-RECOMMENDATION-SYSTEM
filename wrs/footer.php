    <footer class="footer-area pt-100">
        <div class="container">
            <div class="row">
                <div class="col-sm-6 col-lg-4">
                    <div class="footer-item">
                        <div class="footer-logo">
                            <h3 style="color:white; margin-bottom: 12px;">Worker Recommendation System</h3>
                            <p style="color:rgba(255,255,255,0.8); font-size: 14px;">
                                Connecting citizens with verified local skilled workers across categories and locations.
                            </p>
                            <ul>
                                <li><a href="#" aria-label="Facebook"><i class="icofont-facebook"></i></a></li>
                                <li><a href="#" aria-label="Twitter"><i class="icofont-twitter"></i></a></li>
                                <li><a href="#" aria-label="YouTube"><i class="icofont-youtube-play"></i></a></li>
                                <li><a href="#" aria-label="Instagram"><i class="icofont-instagram"></i></a></li>
                            </ul>
                        </div>
                    </div>
                </div>
                <div class="col-sm-6 col-lg-4">
                    <div class="footer-item">
                        <div class="footer-links">
                            <h3>Quick Links</h3>
                            <ul>
                                <li><a href="index.php"><i class="icofont-simple-right"></i>Home</a></li>
                                <li><a href="aboutus.php"><i class="icofont-simple-right"></i>About Us</a></li>
                                <li><a href="contact.php"><i class="icofont-simple-right"></i>Contact</a></li>
                                <li><a href="login.php"><i class="icofont-simple-right"></i>Worker Login</a></li>
                                <li><a href="reg.php"><i class="icofont-simple-right"></i>Worker Registration</a></li>
                            </ul>
                        </div>
                    </div>
                </div>
                <div class="col-sm-6 col-lg-4">
                    <div class="footer-item">
                        <div class="footer-contact">
                            <h3>Contact Info</h3>
                            <div class="contact-inner">
                                <ul>
                                    <li>
                                        <i class="icofont-location-pin"></i>
                                        <a href="contact.php">Kolhapur, Maharashtra</a>
                                    </li>
                                    <li>
                                        <i class="icofont-ui-call"></i>
                                        <a href="tel:+911234567890">+91 123-456-7890</a>
                                    </li>
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="copyright-area">
                <p>Copyright &copy; <?php echo date('Y'); ?> Worker Recommendation System</p>
            </div>
        </div>
    </footer>

    <div class="go-top">
        <i class="icofont-arrow-up"></i>
        <i class="icofont-arrow-up"></i>
    </div>

    <!-- Floating Worker Assistant Chatbot -->
    <button type="button" id="wrsChatToggle" class="wrs-chat-toggle" aria-label="Open Worker Assistant">
        <i class="icofont-ui-chat"></i> Worker Assistant
    </button>

    <div id="wrsChatWindow" class="wrs-chat-window" role="dialog" aria-label="Worker Assistant Chat">
        <div class="wrs-chat-header">
            <h4>Worker Assistant</h4>
            <div style="display:flex;align-items:center;gap:10px;">
                <button type="button" id="wrsChatClear" class="wrs-chat-clear" aria-label="Clear chat">Clear</button>
                <button type="button" id="wrsChatClose" class="wrs-chat-close" aria-label="Close">&times;</button>
            </div>
        </div>
        <div id="wrsChatMessages" class="wrs-chat-messages">
            <div class="wrs-chat-msg bot">
                Hi! Ask me to find a worker by skill, problem, or city (e.g. "my tap is leaking in Pune" or "electrician in Kolhapur").
            </div>
        </div>
        <div class="wrs-chat-chips">
            <button type="button" class="wrs-chat-chip" data-q="electrician in Kolhapur">Electrician in Kolhapur</button>
            <button type="button" class="wrs-chat-chip" data-q="plumber in Pune">Plumber in Pune</button>
            <button type="button" class="wrs-chat-chip" data-q="show all workers">All Workers</button>
            <button type="button" class="wrs-chat-chip" data-q="show categories">Categories</button>
        </div>
        <form id="wrsChatForm" class="wrs-chat-input-row">
            <input type="text" id="wrsChatInput" placeholder="Ask about workers..." autocomplete="off">
            <button type="submit">Send</button>
        </form>
    </div>

    <script src="assets/js/jquery.min.js"></script>
    <script src="assets/js/popper.min.js"></script>
    <script src="assets/js/bootstrap.min.js"></script>
    <script src="assets/js/form-validator.min.js"></script>
    <script src="assets/js/jquery.ajaxchimp.min.js"></script>
    <script src="assets/js/jquery.meanmenu.js"></script>
    <script src="assets/js/jquery-modal-video.min.js"></script>
    <script src="assets/js/wow.min.js"></script>
    <script src="assets/js/lightbox.min.js"></script>
    <script src="assets/js/owl.carousel.min.js"></script>
    <script src="assets/js/odometer.min.js"></script>
    <script src="assets/js/jquery.appear.min.js"></script>
    <script src="assets/js/jquery.nice-select.min.js"></script>
    <script src="assets/js/custom.js"></script>
    <script src="assets/js/wrs-chatbot.js"></script>
</body>
</html>
