/**
 * SKYCAST 3D Weather Engine (Three.js)
 * Renders weather-reactive 3D atmospheric backgrounds and the interactive 3D Earth Globe.
 */
(function () {
  if (typeof THREE === "undefined") return;

  // --- 1. Atmospheric 3D Background ---
  const bgCanvas = document.getElementById("weather-3d-bg");
  let bgScene, bgCamera, bgRenderer, particleSystem, sunMesh, flashLight;
  let currentMode = "clear";

  function initAtmosphericBg() {
    if (!bgCanvas) return;
    bgScene = new THREE.Scene();
    bgCamera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
    bgCamera.position.z = 30;

    bgRenderer = new THREE.WebGLRenderer({ canvas: bgCanvas, alpha: true, antialias: true });
    bgRenderer.setSize(window.innerWidth, window.innerHeight);
    bgRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

    const ambient = new THREE.AmbientLight(0x7dd3fc, 0.7);
    bgScene.add(ambient);

    flashLight = new THREE.PointLight(0xffffff, 0, 100);
    flashLight.position.set(0, 15, 10);
    bgScene.add(flashLight);

    setWeatherVisual("clear", false);
    animateBg();

    window.addEventListener("resize", () => {
      if (!bgRenderer || !bgCamera) return;
      bgCamera.aspect = window.innerWidth / window.innerHeight;
      bgCamera.updateProjectionMatrix();
      bgRenderer.setSize(window.innerWidth, window.innerHeight);
    });
  }

  function clearSceneObjects() {
    if (particleSystem) {
      bgScene.remove(particleSystem);
      particleSystem.geometry.dispose();
      particleSystem.material.dispose();
      particleSystem = null;
    }
    if (sunMesh) {
      bgScene.remove(sunMesh);
      sunMesh.geometry.dispose();
      sunMesh.material.dispose();
      sunMesh = null;
    }
  }

  function applySkyGradient(mode) {
    const gradients = {
      clear: "radial-gradient(circle at 80% 15%, rgba(250, 204, 21, 0.28), transparent 45%), linear-gradient(135deg, #0f294a 0%, #1e4e79 50%, #0b192c 100%)",
      clouds: "radial-gradient(circle at 25% 20%, rgba(148, 163, 184, 0.25), transparent 50%), linear-gradient(135deg, #172235 0%, #27374d 55%, #101827 100%)",
      rain: "radial-gradient(circle at 50% 0%, rgba(56, 189, 248, 0.22), transparent 55%), linear-gradient(180deg, #0b1320 0%, #16263b 60%, #09111d 100%)",
      snow: "radial-gradient(circle at 50% 10%, rgba(248, 250, 252, 0.22), transparent 50%), linear-gradient(180deg, #1e293b 0%, #334155 60%, #0f172a 100%)",
      thunder: "radial-gradient(circle at 50% 15%, rgba(167, 139, 250, 0.25), transparent 50%), linear-gradient(180deg, #090d16 0%, #1a1630 60%, #070a12 100%)",
      night: "radial-gradient(circle at 85% 15%, rgba(125, 211, 252, 0.16), transparent 40%), linear-gradient(180deg, #050811 0%, #0d1526 60%, #070b14 100%)",
    };
    if (document.documentElement.getAttribute("data-theme") !== "light") {
      document.body.style.backgroundImage = gradients[mode] || gradients.clear;
      document.body.style.backgroundAttachment = "fixed";
    }
  }

  function setWeatherVisual(condition, isNight) {
    if (!bgScene) return;
    clearSceneObjects();

    const cond = (condition || "clear").toLowerCase();
    if (isNight) currentMode = "night";
    else if (cond.includes("thunder")) currentMode = "thunder";
    else if (cond.includes("rain") || cond.includes("drizzle")) currentMode = "rain";
    else if (cond.includes("snow")) currentMode = "snow";
    else if (cond.includes("cloud") || cond.includes("mist") || cond.includes("fog")) currentMode = "clouds";
    else currentMode = "clear";

    applySkyGradient(currentMode);

    const count = currentMode === "rain" ? 900 : currentMode === "snow" ? 600 : 350;
    const geometry = new THREE.BufferGeometry();
    const positions = new Float32Array(count * 3);
    for (let i = 0; i < count * 3; i += 3) {
      positions[i] = (Math.random() - 0.5) * 60;
      positions[i + 1] = (Math.random() - 0.5) * 45;
      positions[i + 2] = (Math.random() - 0.5) * 30;
    }
    geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));

    let color = 0x7dd3fc;
    let size = 0.18;
    if (currentMode === "rain" || currentMode === "thunder") {
      color = 0x38bdf8;
      size = 0.14;
    } else if (currentMode === "snow") {
      color = 0xf8fafc;
      size = 0.25;
    } else if (currentMode === "night") {
      color = 0xfacc15;
      size = 0.12;
    } else if (currentMode === "clear") {
      color = 0xfacc15;
      size = 0.16;
      const sunGeo = new THREE.SphereGeometry(3.2, 32, 32);
      const sunMat = new THREE.MeshBasicMaterial({ color: 0xfb923c, transparent: true, opacity: 0.28 });
      sunMesh = new THREE.Mesh(sunGeo, sunMat);
      sunMesh.position.set(14, 10, -10);
      bgScene.add(sunMesh);
    }

    const material = new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.75 });
    particleSystem = new THREE.Points(geometry, material);
    bgScene.add(particleSystem);
  }

  function animateBg() {
    requestAnimationFrame(animateBg);
    if (particleSystem) {
      const pos = particleSystem.geometry.attributes.position.array;
      for (let i = 1; i < pos.length; i += 3) {
        if (currentMode === "rain" || currentMode === "thunder") {
          pos[i] -= 0.35;
          if (pos[i] < -22) pos[i] = 22;
        } else if (currentMode === "snow") {
          pos[i] -= 0.08;
          if (pos[i] < -22) pos[i] = 22;
        } else {
          pos[i] += 0.008;
          if (pos[i] > 22) pos[i] = -22;
        }
      }
      particleSystem.geometry.attributes.position.needsUpdate = true;
      particleSystem.rotation.y += 0.0007;
    }

    if (sunMesh) {
      sunMesh.rotation.y += 0.003;
    }

    if (currentMode === "thunder" && flashLight) {
      if (Math.random() > 0.985) flashLight.intensity = 4;
      else flashLight.intensity *= 0.85;
    } else if (flashLight) {
      flashLight.intensity = 0;
    }

    bgRenderer.render(bgScene, bgCamera);
  }

  // --- 2. Interactive 3D Weather Globe ---
  function initGlobe(containerId, citiesData, onSelectCity) {
    const container = document.getElementById(containerId);
    if (!container) return null;

    const width = container.clientWidth || 600;
    const height = container.clientHeight || 500;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
    camera.position.z = 4.2;

    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.innerHTML = "";
    container.appendChild(renderer.domElement);

    const ambient = new THREE.AmbientLight(0xffffff, 0.75);
    scene.add(ambient);
    const dirLight = new THREE.DirectionalLight(0x38bdf8, 1.2);
    dirLight.position.set(5, 3, 5);
    scene.add(dirLight);

    const globeGroup = new THREE.Group();
    scene.add(globeGroup);

    // Earth sphere with procedural wireframe + atmospheric glow
    const earthGeo = new THREE.SphereGeometry(1.45, 48, 48);
    const earthMat = new THREE.MeshPhongMaterial({
      color: 0x0f294a,
      emissive: 0x081629,
      specular: 0x38bdf8,
      shininess: 25,
    });
    const earthMesh = new THREE.Mesh(earthGeo, earthMat);
    globeGroup.add(earthMesh);

    const wireGeo = new THREE.SphereGeometry(1.465, 24, 24);
    const wireMat = new THREE.MeshBasicMaterial({
      color: 0x38bdf8,
      wireframe: true,
      transparent: true,
      opacity: 0.22,
    });
    globeGroup.add(new THREE.Mesh(wireGeo, wireMat));

    // Atmosphere halo
    const haloGeo = new THREE.SphereGeometry(1.56, 32, 32);
    const haloMat = new THREE.MeshBasicMaterial({
      color: 0x7dd3fc,
      transparent: true,
      opacity: 0.1,
      side: THREE.BackSide,
    });
    globeGroup.add(new THREE.Mesh(haloGeo, haloMat));

    const markerMeshes = [];
    function latLonToVec3(lat, lon, radius) {
      const phi = (90 - lat) * (Math.PI / 180);
      const theta = (lon + 180) * (Math.PI / 180);
      return new THREE.Vector3(
        -radius * Math.sin(phi) * Math.cos(theta),
        radius * Math.cos(phi),
        radius * Math.sin(phi) * Math.sin(theta)
      );
    }

    (citiesData || []).forEach((c) => {
      const markerGeo = new THREE.SphereGeometry(0.045, 16, 16);
      const markerMat = new THREE.MeshBasicMaterial({ color: 0xfacc15 });
      const marker = new THREE.Mesh(markerGeo, markerMat);
      marker.position.copy(latLonToVec3(c.lat, c.lon, 1.49));
      marker.userData = c;
      globeGroup.add(marker);
      markerMeshes.push(marker);
    });

    let isDragging = false;
    let prevX = 0;
    let prevY = 0;
    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();

    renderer.domElement.addEventListener("pointerdown", (e) => {
      isDragging = true;
      prevX = e.clientX;
      prevY = e.clientY;
    });
    window.addEventListener("pointerup", () => { isDragging = false; });
    renderer.domElement.addEventListener("pointermove", (e) => {
      if (!isDragging) return;
      const dx = e.clientX - prevX;
      const dy = e.clientY - prevY;
      globeGroup.rotation.y += dx * 0.006;
      globeGroup.rotation.x += dy * 0.006;
      prevX = e.clientX;
      prevY = e.clientY;
    });

    renderer.domElement.addEventListener("click", (e) => {
      const rect = renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(mouse, camera);
      const hits = raycaster.intersectObjects(markerMeshes);
      if (hits.length > 0 && typeof onSelectCity === "function") {
        onSelectCity(hits[0].object.userData);
      }
    });

    function animateGlobe() {
      requestAnimationFrame(animateGlobe);
      if (!isDragging) globeGroup.rotation.y += 0.0025;
      renderer.render(scene, camera);
    }
    animateGlobe();

    window.addEventListener("resize", () => {
      const w = container.clientWidth;
      const h = container.clientHeight;
      if (!w || !h) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    });
  }

  window.SKYCAST_3D = {
    initAtmosphericBg,
    setWeatherVisual,
    initGlobe,
  };

  document.addEventListener("DOMContentLoaded", initAtmosphericBg);
})();
