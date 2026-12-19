import { google } from "googleapis";

const auth = new google.auth.GoogleAuth({ scopes: ["https://www.googleapis.com/auth/spreadsheets"] });
const sheets = google.sheets({ version: "v4", auth });

export const saveLead = (id, row) => sheets.spreadsheets.values.append({ spreadsheetId: id, requestBody: { values: [row] } });
