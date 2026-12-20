// Start the canvas app once the whole page has loaded
window.addEventListener("load", windowLoadHandler, false);

// Radius of the particle sphere (the first slider changes this)
var sphereRad = 140;
// Scale multiplier applied to the projection (the second slider changes this)
var radius_sp = 1;

// ===================== DEBUG HELPER =====================
// Safe console logger: if console is unavailable, it fails silently
var Debugger = function () { };
Debugger.log = function (message) {
	try {
		console.log(message);
	}
	catch (exception) {
		return;
	}
}

// Called when the page loads
function windowLoadHandler() {
	canvasApp();
}

// Uses Modernizr (loaded in the HTML head) to check that <canvas> is supported
function canvasSupport() {
	return Modernizr.canvas;
}

// ===================== MAIN CANVAS APP =====================
function canvasApp() {
	// Stop if the browser has no canvas support
	if (!canvasSupport()) {
		return;
	}

	// Get the #canvasOne element and its 2D drawing context
	var theCanvas = document.getElementById("canvasOne");
	var context = theCanvas.getContext("2d");

	// ---------- Variables ----------
	var displayWidth;            // canvas width
	var displayHeight;           // canvas height
	var timer;                   // id of the setInterval animation loop
	var wait;                    // frames to wait between adding batches of particles
	var count;                   // frame counter used with wait
	var numToAddEachFrame;       // how many particles are created per batch
	var particleList;            // linked list of active (visible) particles
	var recycleBin;              // linked list of dead particles, kept for reuse
	var particleAlpha;           // maximum opacity of a particle
	var r, g, b;                 // particle colour channels
	var fLen;                    // focal length: distance from viewer to z=0
	var m;                       // perspective scale factor for the current particle
	var projCenterX;             // screen x of the projection origin
	var projCenterY;             // screen y of the projection origin
	var zMax;                    // particles closer than this are not drawn
	var turnAngle;               // current rotation angle of the sphere
	var turnSpeed;               // rotation speed per frame
	var sphereCenterX, sphereCenterY, sphereCenterZ; // centre of the sphere in 3D
	var particleRad;             // base particle size
	var zeroAlphaDepth;          // depth at which particles become fully transparent
	var randAccelX, randAccelY, randAccelZ; // random jitter strength per axis
	var gravity;                 // constant vertical acceleration
	var rgbString;               // "rgba(r,g,b," start of the colour string
	// These are declared once here so they are not re-created on every frame
	var p;                       // current particle in the loop
	var outsideTest;             // true if the particle is outside the visible area
	var nextParticle;            // next particle (saved before p may be recycled)
	var sinAngle;                // sine of turnAngle
	var cosAngle;                // cosine of turnAngle
	var rotX, rotZ;              // x and z after rotating around the vertical axis
	var depthAlphaFactor;        // extra fade based on depth
	var i;                       // loop counter
	var theta, phi;              // spherical angles for random point on the sphere
	var x0, y0, z0;              // starting position of a new particle

	// Run setup immediately
	init();

	// ===================== INITIALISATION =====================
	// Exposed to Python (eel) so the backend can restart/reset the animation.
	// Note: it is called here before eel.expose runs, which is fine for function declarations.
	eel.expose(init)
	function init() {
		wait = 1;                    // add particles every frame
		count = wait - 1;            // so the first frame adds particles right away
		numToAddEachFrame = 8;       // 8 new particles per batch

		// Particle colour (blue)
		r = 0;
		g = 72;
		b = 255;

		// Colour prefix; the alpha value is appended later when drawing
		rgbString = "rgba(" + r + "," + g + "," + b + ",";
		particleAlpha = 1;           // maximum alpha

		// Use the canvas's own size
		displayWidth = theCanvas.width;
		displayHeight = theCanvas.height;

		fLen = 320;                  // distance from the viewer to z=0

		// Put the 3D origin in the middle of the canvas
		projCenterX = displayWidth / 2;
		projCenterY = displayHeight / 2;

		// Do not draw particles too close to the viewer
		zMax = fLen - 2;

		// Empty lists for active and recycled particles
		particleList = {};
		recycleBin = {};

		// Random jitter added to particle velocity each frame
		randAccelX = 0.1;
		randAccelY = 0.1;
		randAccelZ = 0.1;

		// Vertical force (0 = none; positive falls, negative floats up)
		gravity = -0;

		particleRad = 1.8;           // base dot size

		// Sphere centre: pushed back along z so it sits in front of the viewer's focus
		sphereCenterX = 0;
		sphereCenterY = 0;
		sphereCenterZ = -3 - sphereRad;

		// Particles fade out as they move further back, reaching 0 at this depth
		zeroAlphaDepth = -750;

		// One full rotation takes 1200 frames
		turnSpeed = 2 * Math.PI / 1200;
		turnAngle = 0;               // start angle

		// Start the animation loop (about every 0.42 ms; the browser limits this in practice)
		timer = setInterval(onTimer, 10 / 24);
	}

	// ===================== ANIMATION LOOP =====================
	// Runs every tick: adds particles, rotates the view, updates and draws each particle
	function onTimer() {
		// ---------- Add new particles ----------
		count++;
		if (count >= wait) {

			count = 0;
			for (i = 0; i < numToAddEachFrame; i++) {
				// Pick a random point on the sphere surface (spherical coordinates)
				theta = Math.random() * 2 * Math.PI;
				phi = Math.acos(Math.random() * 2 - 1);
				x0 = sphereRad * Math.sin(phi) * Math.cos(theta);
				y0 = sphereRad * Math.sin(phi) * Math.sin(theta);
				z0 = sphereRad * Math.cos(phi);

				// Create the particle with a small outward velocity
				// (it only starts moving after its "stuck" time passes)
				var p = addParticle(x0, sphereCenterY + y0, sphereCenterZ + z0, 0.002 * x0, 0.002 * y0, 0.002 * z0);

				// Opacity envelope: fade in (attack), stay (hold), fade out (decay), in frames
				p.attack = 50;
				p.hold = 50;
				p.decay = 100;
				p.initValue = 0;              // alpha at start
				p.holdValue = particleAlpha;  // alpha during hold
				p.lastValue = 0;              // alpha at end

				// Stay in place until this many frames have passed
				p.stuckTime = 90 + Math.random() * 20;

				// Per-particle acceleration (only gravity; random jitter is added later)
				p.accelX = 0;
				p.accelY = gravity;
				p.accelZ = 0;
			}
		}

		// ---------- Rotate the view ----------
		turnAngle = (turnAngle + turnSpeed) % (2 * Math.PI);
		sinAngle = Math.sin(turnAngle);
		cosAngle = Math.cos(turnAngle);

		// ---------- Clear the canvas with a black background ----------
		context.fillStyle = "#000000";
		context.fillRect(0, 0, displayWidth, displayHeight);

		// ---------- Update and draw every particle ----------
		p = particleList.first;
		while (p != null) {
			// Save the next particle now, since p may be recycled below
			nextParticle = p.next;

			// Age the particle by one frame
			p.age++;

			// Once past its stuck time, apply acceleration + random jitter and move
			if (p.age > p.stuckTime) {
				p.velX += p.accelX + randAccelX * (Math.random() * 2 - 1);
				p.velY += p.accelY + randAccelY * (Math.random() * 2 - 1);
				p.velZ += p.accelZ + randAccelZ * (Math.random() * 2 - 1);

				p.x += p.velX;
				p.y += p.velY;
				p.z += p.velZ;
			}

			/*
			Two steps to get screen coordinates:
			1. Rotate x and z around the sphere's vertical axis (y stays the same).
			2. Project the rotated 3D point onto the 2D screen using perspective.
			*/
			rotX = cosAngle * p.x + sinAngle * (p.z - sphereCenterZ);
			rotZ = -sinAngle * p.x + cosAngle * (p.z - sphereCenterZ) + sphereCenterZ;
			m = radius_sp * fLen / (fLen - rotZ);   // perspective scale (closer = bigger)
			p.projX = rotX * m + projCenterX;       // final screen x
			p.projY = p.y * m + projCenterY;        // final screen y

			// Update opacity using the attack / hold / decay envelope
			if (p.age < p.attack + p.hold + p.decay) {
				if (p.age < p.attack) {
					// Fading in
					p.alpha = (p.holdValue - p.initValue) / p.attack * p.age + p.initValue;
				}
				else if (p.age < p.attack + p.hold) {
					// Fully visible
					p.alpha = p.holdValue;
				}
				else if (p.age < p.attack + p.hold + p.decay) {
					// Fading out
					p.alpha = (p.lastValue - p.holdValue) / p.decay * (p.age - p.attack - p.hold) + p.holdValue;
				}
			}
			else {
				// Lifetime over
				p.dead = true;
			}

			// Check if the particle is outside the canvas or too close to the viewer
			if ((p.projX > displayWidth) || (p.projX < 0) || (p.projY < 0) || (p.projY > displayHeight) || (rotZ > zMax)) {
				outsideTest = true;
			}
			else {
				outsideTest = false;
			}

			// Dead or off-screen particles go to the recycle bin
			if (outsideTest || p.dead) {
				recycle(p);
			}

			else {
				// Fade particles that are further away (depth-based darkening), clamped to 0..1
				depthAlphaFactor = (1 - rotZ / zeroAlphaDepth);
				depthAlphaFactor = (depthAlphaFactor > 1) ? 1 : ((depthAlphaFactor < 0) ? 0 : depthAlphaFactor);
				context.fillStyle = rgbString + depthAlphaFactor * p.alpha + ")";

				// Draw the particle as a filled circle; size scales with perspective
				context.beginPath();
				context.arc(p.projX, p.projY, m * particleRad, 0, 2 * Math.PI, false);
				context.closePath();
				context.fill();
			}

			// Move on to the next particle
			p = nextParticle;
		}
	}

	// ===================== PARTICLE MANAGEMENT =====================
	// Creates (or reuses) a particle, adds it to the front of particleList,
	// and sets its position (x0,y0,z0) and velocity (vx0,vy0,vz0)
	function addParticle(x0, y0, z0, vx0, vy0, vz0) {
		var newParticle;
		var color;   // unused

		// Reuse a particle from the recycle bin if one is available
		if (recycleBin.first != null) {
			newParticle = recycleBin.first;
			// Remove it from the bin
			if (newParticle.next != null) {
				recycleBin.first = newParticle.next;
				newParticle.next.prev = null;
			}
			else {
				recycleBin.first = null;
			}
		}
		// Otherwise create a new empty particle object
		else {
			newParticle = {};
		}

		// Insert at the beginning of the active particle list
		if (particleList.first == null) {
			// List was empty
			particleList.first = newParticle;
			newParticle.prev = null;
			newParticle.next = null;
		}
		else {
			newParticle.next = particleList.first;
			particleList.first.prev = newParticle;
			particleList.first = newParticle;
			newParticle.prev = null;
		}

		// Set the starting state
		newParticle.x = x0;
		newParticle.y = y0;
		newParticle.z = z0;
		newParticle.velX = vx0;
		newParticle.velY = vy0;
		newParticle.velZ = vz0;
		newParticle.age = 0;
		newParticle.dead = false;
		// Random flag (not used elsewhere in this code)
		if (Math.random() < 0.5) {
			newParticle.right = true;
		}
		else {
			newParticle.right = false;
		}
		return newParticle;
	}

	// Moves a particle from the active list to the recycle bin
	function recycle(p) {
		// ---- Remove from particleList ----
		if (particleList.first == p) {
			// It is the first item
			if (p.next != null) {
				p.next.prev = null;
				particleList.first = p.next;
			}
			else {
				particleList.first = null;
			}
		}
		else {
			if (p.next == null) {
				// It is the last item
				p.prev.next = null;
			}
			else {
				// It is in the middle
				p.prev.next = p.next;
				p.next.prev = p.prev;
			}
		}
		// ---- Add to the front of recycleBin ----
		if (recycleBin.first == null) {
			recycleBin.first = p;
			p.prev = null;
			p.next = null;
		}
		else {
			p.next = recycleBin.first;
			recycleBin.first.prev = p;
			recycleBin.first = p;
			p.prev = null;
		}
	}
}


// ===================== jQuery UI SLIDERS =====================
// Slider that changes the sphere radius (20 to 500).
// Only works if an element with id="slider-range" exists in the HTML.
$(function () {
	$("#slider-range").slider({
		range: false,
		min: 20,
		max: 500,
		value: 280,
		slide: function (event, ui) {
			console.log(ui.value);
			sphereRad = ui.value;   // new radius is used for particles created from now on
		}
	});
});

// Slider that changes the projection scale (1.0 to 2.0).
// Only works if an element with id="slider-test" exists in the HTML.
$(function () {
	$("#slider-test").slider({
		range: false,
		min: 1.0,
		max: 2.0,
		value: 1,
		step: 0.01,
		slide: function (event, ui) {
			radius_sp = ui.value;   // scales the whole sphere on screen
		}
	});
});