// Wait for DOM to be fully loaded
document.addEventListener("DOMContentLoaded", function () {
    const loginForm = document.getElementById("login_form");
    const loginMessage = document.getElementById("login_message");

    if (!loginForm) return;

    loginForm.addEventListener("submit", function (e) {
        e.preventDefault();

        const email = document.getElementById("email").value.trim().toLowerCase();
        const password = document.getElementById("password").value.trim();
        const role = document.getElementById("role").value.trim();

        if (!email || !password || !role) {
            if (loginMessage) {
                loginMessage.textContent = "Please fill in all required fields";
                loginMessage.className = "alert alert-error";
                loginMessage.style.display = "block";
            } else {
                alert("Please fill in all required fields");
            }
            return;
        }

        // Backend expects keys: e, p, r (not email, password, role)
        const payload = {
            e: email,
            p: password,
            r: role,
        };

        // Use a relative URL so it works on both 127.0.0.1 and localhost
        fetch("/login_validation/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        })
            .then((res) => res.json())
            .then((data) => {
                // On success backend returns r_url and id
                if (data && data.r_url && data.id) {
                    window.location.href = `/${data.r_url}/${data.id}/`;
                } else {
                    const msg =
                        typeof data === "string"
                            ? data
                            : (data.msg || "Invalid email, password, or role");
                    if (loginMessage) {
                        loginMessage.textContent = msg;
                        loginMessage.className = "alert alert-error";
                        loginMessage.style.display = "block";
                    } else {
                        alert(msg);
                    }
                }
            })
            .catch((error) => {
                console.error(error);
                if (loginMessage) {
                    loginMessage.textContent = "Server error while logging in";
                    loginMessage.className = "alert alert-error";
                    loginMessage.style.display = "block";
                } else {
                    alert("Server error while logging in");
                }
            });
    });
});