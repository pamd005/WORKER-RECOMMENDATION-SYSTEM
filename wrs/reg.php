<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Worker Recommendation System - Register</title>
    <style>
        body {
            background-image: url(2.jfif);
            background-repeat: no-repeat;
            background-size: 1700px 830px;
            color: white;
        }
        h2 {
            border: 1px;
            background-origin: border-box;
            color: white;
            display: inline;
        }
        h1 {
            color: black;
        }
        button {
            background-color: tomato;
            padding: 7px;
            width: 150px;
            font-size: 20px;
            border-radius: 25px;
        }
        td {
            font-size: 20px;
        }
    </style>
</head>
<body>
    <center>
        <h1 style="color: white; font-size:300%;">Registration Form</h1>
        <br><br><br><br><br><br>
        <?php if (isset($_GET['status']) && $_GET['status'] === 'failed'): ?>
            <h2 style="color:red">User already exists..please try another mobile no.</h2><br><br>
        <?php elseif (isset($_GET['status']) && $_GET['status'] === 'invalid'): ?>
            <h2 style="color:red">Please fill all required fields.</h2><br><br>
        <?php endif; ?>

        <form action="insert_worker.php" method="post">
            <table>
                <tr>
                    <td>Name</td>
                    <td><input type="text" name="name" id="name" style="color: darkred; font-size:80%; padding: 5px;" required></td>
                </tr>
                <tr>
                    <td>Mobile</td>
                    <td><br><input type="number" name="mobile" id="mobile" style="color: darkblue; font-size:80%; padding: 5px;" required></td>
                </tr>
                <tr>
                    <td>Password</td>
                    <td><br><input type="password" name="password" id="password" style="color: darkblue; font-size:80%; padding: 5px;" required></td>
                </tr>
                <tr>
                    <td>Confirm Password</td>
                    <td><br><input type="password" id="confirm_password" style="color: darkblue; font-size:80%; padding: 5px;" required></td>
                </tr>
                <tr>
                    <td></td>
                    <td><br><button type="submit" style="color: black; font-size:150%; padding: 5px; border-radius: 10px" name="save" onclick="return confirm_pass();">Register</button></td>
                </tr>
            </table>
            <br>
            <a href="login.php" style="color:white">Already have account? Login Now</a>
        </form>
    </center>

    <script>
        function confirm_pass() {
            var pass = document.getElementById('password').value;
            var confirm_pass = document.getElementById('confirm_password').value;
            if (pass !== confirm_pass) {
                alert("Password does not match");
                return false;
            }
            return true;
        }
    </script>
</body>
</html>
