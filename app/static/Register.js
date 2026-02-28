document.addEventListener("DOMContentLoaded", function () {
    const regForm = document.getElementById("reg_form");
    const regMessage = document.getElementById("reg_message");

    if (!regForm) return;

    regForm.addEventListener("submit", function (e) {
        e.preventDefault();

        const name = document.getElementById("name").value.trim();
        const email = document.getElementById("email").value.trim().toLowerCase();
        const phNum = document.getElementById("phNum").value.trim();
        const password = document.getElementById("password").value.trim();
        const c_password = document.getElementById("c_password").value.trim();
        const role = document.getElementById("role").value.trim();
        const specialization = document.getElementById("specialization")?.value?.trim() || "";
        const ageRaw = document.getElementById("age")?.value?.trim() || "";

        if (!name || !email || !phNum || !password || !c_password || !role) {
            if (regMessage) {
                regMessage.textContent = "All fields are required";
                regMessage.className = "alert alert-error";
                regMessage.style.display = "block";
            } else {
                alert("All fields are required");
            }
            return;
        }

        if (role === "Doctor" && !specialization) {
            if (regMessage) {
                regMessage.textContent = "Please select your specialization";
                regMessage.className = "alert alert-error";
                regMessage.style.display = "block";
            } else {
                alert("Please select your specialization");
            }
            return;
        }

        if (role === "Patient") {
            const ageNum = Number(ageRaw);
            if (ageRaw === "" || Number.isNaN(ageNum) || !Number.isFinite(ageNum)) {
                if (regMessage) {
                    regMessage.textContent = "Please enter a valid age";
                    regMessage.className = "alert alert-error";
                    regMessage.style.display = "block";
                } else {
                    alert("Please enter a valid age");
                }
                return;
            }
            if (!Number.isInteger(ageNum) || ageNum < 0 || ageNum > 150) {
                if (regMessage) {
                    regMessage.textContent = "Age must be an integer between 0 and 150";
                    regMessage.className = "alert alert-error";
                    regMessage.style.display = "block";
                } else {
                    alert("Age must be an integer between 0 and 150");
                }
                return;
            }
        }

        if (password !== c_password) {
            if (regMessage) {
                regMessage.textContent = "Passwords do not match";
                regMessage.className = "alert alert-error";
                regMessage.style.display = "block";
            } else {
                alert("Passwords do not match");
            }
            return;
        }

        const payload = {
            n: name,
            e: email,
            ph: phNum,
            p: password,
            cp: c_password,
            r: role,
        };
        if (role === "Doctor") {
            payload.spec = specialization;
        }
        if (role === "Patient") {
            payload.age = Number(ageRaw);
        }

        fetch("/api/register/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        })
            .then((res) => res.json())
            .then((data) => {
                // Backend currently returns {"msg": "..."} on success
                if (data && data.msg && data.msg.includes("added successfully")) {
                    if (regMessage) {
                        regMessage.textContent = "Registered successfully. Redirecting to login...";
                        regMessage.className = "alert alert-success";
                        regMessage.style.display = "block";
                    } else {
                        alert("Registered successfully");
                    }
                    setTimeout(() => {
                        window.location.href = "/login/";
                    }, 800);
                } else {
                    const msg =
                        typeof data === "string"
                            ? data
                            : (data.msg || data.message || "Registration failed");
                    if (regMessage) {
                        regMessage.textContent = msg;
                        regMessage.className = "alert alert-error";
                        regMessage.style.display = "block";
                    } else {
                        alert(msg);
                    }
                }
            })
            .catch((error) => {
                console.error(error);
                if (regMessage) {
                    regMessage.textContent = "Server error while registering";
                    regMessage.className = "alert alert-error";
                    regMessage.style.display = "block";
                } else {
                    alert("Server error while registering");
                }
            });
    });
});