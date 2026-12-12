
let currentEmail = "";

const emailForm = document.getElementById("email-form");
const otpForm = document.getElementById("otp-form");

const loginSection = document.getElementById("login-section");
const otpSection = document.getElementById("otp-section");

const loginMessage = document.getElementById("login-message");
const otpMessage = document.getElementById("otp-message");

const emailInput = document.getElementById("login-email");
const otpInput = document.getElementById("otp-input");

// Request OTP
emailForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    currentEmail = emailInput.value.trim().toLowerCase();
    loginMessage.textContent = "Sending OTP...";

    try {
        const response = await fetch("/request-otp", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email: currentEmail })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to request OTP.");
        }

        loginMessage.textContent = "";
        otpMessage.textContent =
            "If this email is registered, an OTP has been sent.";

        loginSection.style.display = "none";
        otpSection.style.display = "block";

    } catch (error) {
        loginMessage.textContent = error.message;
    }
});

// Verify OTP
otpForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const otp = otpInput.value.trim();
    otpMessage.textContent = "Verifying OTP...";

    try {
        const response = await fetch("/verify-otp", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: currentEmail,
                otp: otp
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "OTP verification failed.");
        }

        otpMessage.textContent = "Login successful! Redirecting...";
        window.location.href = "/";

    } catch (error) {
        otpMessage.textContent = error.message;
    }
});

// Resend OTP
document.getElementById("resend-otp").addEventListener("click", async () => {
    otpMessage.textContent = "Requesting a new OTP...";

    try {
        const response = await fetch("/request-otp", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email: currentEmail })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to resend OTP.");
        }

        otpMessage.textContent =
            "If this email is registered, an OTP has been sent.";

    } catch (error) {
        otpMessage.textContent = error.message;
    }
});

// Change email
document.getElementById("change-email").addEventListener("click", (event) => {
    event.preventDefault();

    otpSection.style.display = "none";
    loginSection.style.display = "block";

    otpInput.value = "";
    otpMessage.textContent = "";
    loginMessage.textContent = "";
});
