import express from "express";
import * as path from "path";

const app = express();
app.set("views", path.join(__dirname, "/"));
app.set("view engine", "jade");

const socket = "/run/kitty/frontend.sock";
const backendUrl = process.env.BACKEND_URL || "http://backend:3000";

app.get("/", async (_req, res) => {
    try {
        const catResponse = await fetch(`${backendUrl}/cat_get`, {
            signal: AbortSignal.timeout(10000),
        });
        if (!catResponse.ok) {
            res.sendStatus(502);
            return;
        }
        const catUrl = await catResponse.text();
        res.render("index.jade", { title: "KITTY Frontend", cat_url: catUrl });
    } catch (error) {
        console.error(error);
        res.sendStatus(502);
    }
});

app.listen(socket, () => {
    console.log(`Frontend app listening on ${socket}`);
});
