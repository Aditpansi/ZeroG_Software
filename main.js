const { app, BrowserWindow } = require("electron");
const path = require("path");
const { spawn } = require("child_process");

let flaskProcess;

function startFlask() {
  const pythonPath = "C:\\Users\\momen\\AppData\\Local\\Microsoft\\WindowsApps\\python3.13.exe";
  const scriptPath = path.join(__dirname, "backend", "main.py");

  console.log(`[Flask] Starting: ${scriptPath}`);

  flaskProcess = spawn(pythonPath, [scriptPath]);

  flaskProcess.stdout.on("data", (data) => {
    console.log(`[Flask] ${data}`);
  });

  flaskProcess.stderr.on("data", (data) => {
    console.error(`[Flask ERROR]: ${data}`);
  });

  flaskProcess.on("close", (code) => {
    console.log(`[Flask exited with code ${code}]`);
  });
}

function createWindow() {
  const mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    icon: path.join(__dirname, "ZERO_G.ico"),
    autoHideMenuBar: true,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false,
    },
  });

  // Load the local frontend file (not Flask root)
  mainWindow.loadFile(path.join(__dirname, "frontend", "index.html"));

  // Optional: open DevTools for debugging
  // mainWindow.webContents.openDevTools();
}

app.whenReady().then(() => {
  startFlask();

  // Wait 2 seconds to let Flask start before opening UI
  setTimeout(createWindow, 2000);
});

app.on("window-all-closed", () => {
  if (flaskProcess) flaskProcess.kill();
  if (process.platform !== "darwin") app.quit();
});
