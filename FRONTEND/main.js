// Run everything after the page (DOM) has fully loaded

$(document).ready(function () {

    // ===================== STARTUP =====================

    // Call the Python function init(). Eel needs the double () :
    // the first () sends the call, the second () runs it and waits for the result
    eel.init()()


    // Animate every element with the .text class (e.g. "Ask me anything")
    // using Textillate: bounce in, then bounce out, repeating
    $('.text').textillate({
        loop: true,
        sync: true,
        in:{
            effect: "bounceIn",
        },
        out: {
            effect: "bounceOut",
        },
    });


    // ===================== SIRI WAVE =====================

    // Create the animated voice wave shown while the assistant is listening
    
    var siriWave = new SiriWave({
        container: document.getElementById("siri-container"), // where the wave is drawn
        width: 800,
        height: 200,
        style: "ios9",      // wave style (iOS 9 look)
        amplitude: "1",     // wave height
        speed: "0.30",      // wave movement speed
        autostart: true     // start animating immediately
      });


    // Animate the message text on the Siri screen (fade up in, fade up out)
    $('.siri-message').textillate({
        loop: true,
        sync: true,
        in:{
            effect: "fadeInUp",
            sync: true,
        },
        out: {
            effect: "fadeOutUp",
            sync: true,
        },
    });


    // ===================== VOICE INPUT =====================

    // Mic button: play the start sound, switch to the Siri screen,
    // and tell Python to start listening for a voice command

    $("#MicBtn").click(function () { 
        eel.playAssistantSound()();            // play the "listening" sound
        $("#Oval").attr("hidden", true);       // hide the main interface
        $("#SiriWave").attr("hidden", false);  // show the Siri wave screen
        eel.allCommands()();                   // Python: listen and handle the command

    });


    // Keyboard shortcut handler for starting voice input

    function doc_keyUp(e) {


        // Triggers when "j" is pressed together with the Meta key
        // (Cmd on Mac, Windows key on Windows)

        if (e.key === 'j' && e.metaKey) {
            eel.playAssistantSound()              // play the "listening" sound
            $("#Oval").attr("hidden", true);      // hide the main interface
            $("#SiriWave").attr("hidden", false); // show the Siri wave screen
            eel.allCommands()()                   // Python: listen and handle the command
        }
    }

    // Listen for key releases anywhere on the page

    document.addEventListener('keyup', doc_keyUp, false);



    // ===================== TEXT INPUT =====================

    // Send a typed message to the assistant

    function PlayAssistant(message) {

        // Ignore empty messages
        if (message != "") {

            $("#Oval").attr("hidden", true);      // hide the main interface
            $("#SiriWave").attr("hidden", false); // show the Siri wave screen
            eel.allCommands(message);             // Python: handle the typed command
            $("#chatbox").val("");                // clear the input box
            $("#MicBtn").attr('hidden', false);   // show mic button again
            $("#SendBtn").attr('hidden', true);   // hide send button again

        }
    }


    // Toggle between the mic and send buttons:
    // empty box -> show mic, text typed -> show send

    function ShowHideButton(message) {
        if (message.length == 0) {
            $("#MicBtn").attr('hidden', false);
            $("#SendBtn").attr('hidden', true);
        }
        else {
            $("#MicBtn").attr('hidden', true);
            $("#SendBtn").attr('hidden', false);
        }
    }

    // After every key release in the text box, update which button is visible
    $("#chatbox").keyup(function () {
        let message = $("#chatbox").val();
        ShowHideButton(message)
    
    });
    
    // Send button: read the typed text and send it to the assistant
    $("#SendBtn").click(function () {
    
        let message = $("#chatbox").val()
        PlayAssistant(message)
    
    });


    // Pressing Enter in the text box also sends the message
    $("#chatbox").keypress(function (e) {
        key = e.which;
        // In JavaScript the value of the Enter key is 13
        if (key == 13) {
            let message = $("#chatbox").val()
            PlayAssistant(message)
        }
    });

});