<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Worker Recommendation System - Login</title>
    <style>
        body {
            background-image: url(2.jfif);
            background-repeat: no-repeat;
            background-size: 1700px 830px;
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
    </style>
</head>
<body>
    <center>
        <h1 style="color: papayawhip; font-size:300%;">Worker Recommendation System</h1>
        <br><br><br>
        <h1 style="color:black;">LOGIN</h1>
        <?php if (isset($_GET['status']) && $_GET['status'] === 'failed'): ?>
            <h2 style="color:red">Wrong username or password..please try again</h2><br><br>
        <?php elseif (isset($_GET['registered'])): ?>
            <h2 style="color:lightgreen">Registration successful! Please login.</h2><br><br>
        <?php endif; ?>

        <form action="check_login.php" method="post">
            <h2>
                <br>
                <input type="number" name="mobile" placeholder="Enter Mobile No." style="color: darkblue; font-size:80%; padding: 5px;" required><br><br>
                <input type="password" name="password" placeholder="Enter Password" style="color: darkblue; font-size:80%; padding: 5px;" required>
            </h2>
            <h4>
                <input type="submit" value="Login" style="color: black; font-size:150%; padding: 5px; border-radius: 10px"><br><br>
            </h4>
        </form>
        <br>
        <a href="reg.php" style="color:white">New User? Register Now</a>
    </center>
</body>
</html>
