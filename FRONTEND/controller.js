// Run everything after the page (DOM) has fully loaded
$(document).ready(function () {



    // ===================== MESSAGE DISPLAY =====================

    // Called from Python (eel) to show text in the on-screen message area
    // (the "Initializing..." heading and the Siri screen message both use .siri-message)

    eel.expose(DisplayMessage)
    function DisplayMessage(message) {
        console.log("Displaying message:", message);

        // Put the new text into every element with the .siri-message class

        $(".siri-message").text(message);

        // Replay the Textillate animation so the new text animates in

        $('.siri-message').textillate('start');

    }

    // ===================== SCREEN SWITCHING =====================

    // Called from Python to return to the main interface:
    // show the Jarvis hood (#Oval) and hide the Siri wave screen

    eel.expose(ShowHood)
    function ShowHood() {
        $("#Oval").attr("hidden", false);
        $("#SiriWave").attr("hidden", true);
    }

        // ===================== CHAT HISTORY PANEL =====================

    // Called from Python to add the USER's message to the chat panel
    // (right-aligned bubble)

    eel.expose(senderText)
    function senderText(message) {
        // The side panel body where all chat bubbles are stored
        var chatBox = document.getElementById("chat-canvas-body");

        // Ignore empty or whitespace-only messages
        if (message.trim() !== "") {
            // Append a new right-aligned message bubble
            chatBox.innerHTML += `<div class="row justify-content-end mb-4">
            <div class = "width-size">
            <div class="sender_message">${message}</div>
        </div>`; 
    
            // Scroll to the bottom of the chat box so the newest message is visible
            chatBox.scrollTop = chatBox.scrollHeight;
        }
    }


    // Called from Python to add JARVIS's reply to the chat panel
    // (left-aligned bubble)
    eel.expose(receiverText)
    function receiverText(message) {

        // The side panel body where all chat bubbles are stored
        var chatBox = document.getElementById("chat-canvas-body");

        // Ignore empty or whitespace-only messages
        if (message.trim() !== "") {

            // Append a new left-aligned message bubble

            chatBox.innerHTML += `<div class="row justify-content-start mb-4">
            <div class = "width-size">
            <div class="receiver_message">${message}</div>
            </div>
        </div>`; 
    
            // Scroll to the bottom of the chat box so the newest message is visible
            chatBox.scrollTop = chatBox.scrollHeight;
        }
        
    }


    // ===================== STARTUP / FACE AUTH SEQUENCE =====================
    // These functions are called by Python in order:
    // Loader -> FaceAuth -> FaceAuthSuccess -> HelloGreet -> hideStart

    // Step 1: hide the loader animation and show the face scanning animation
    eel.expose(hideLoader)
    function hideLoader() {

        $("#Loader").attr("hidden", true);
        $("#FaceAuth").attr("hidden", false);

    }
    // Step 2: face recognised, so hide the scanning animation and show the success animation
    eel.expose(hideFaceAuth)
    function hideFaceAuth() {

        $("#FaceAuth").attr("hidden", true);
        $("#FaceAuthSuccess").attr("hidden", false);

    }


    // Step 3: hide the success animation and show the "Hello" greeting animation 

    eel.expose(hideFaceAuthSuccess)
    function hideFaceAuthSuccess() {


        $("#FaceAuthSuccess").attr("hidden", true);
        $("#HelloGreet").attr("hidden", false);

    }


    // Step 4: hide the whole start screen and reveal the main interface (#Oval)
    eel.expose(hideStart)
    function hideStart() {

        // Hide the start section (loader, face auth, greeting)

        $("#Start").attr("hidden", true);

        // After 1 second, add the zoom-in animation class (from animate.css)

        setTimeout(function () {
            $("#Oval").addClass("animate__animated animate__zoomIn");

        }, 1000)


        // After 1 second, make the main interface visible
        
        setTimeout(function () {
            $("#Oval").attr("hidden", false);
        }, 1000)
    }



});