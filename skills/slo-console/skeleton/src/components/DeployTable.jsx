// MOVE TO: skills/slo-console/app/src/components/DeployTable.jsx
// Criteria 7 and 9. Input: the output of suspectDeploys(...).
//
// TODO: a real <table> with a <caption>, header cells with scope="col":
//       version, deployed (UTC), author, commit, burn (15 min after), status.
// TODO: each row has data-testid="deploy-row"; burn null -> "–".
// TODO: suspect rows get a badge element with data-testid="suspect" and the text "suspect".
// TODO: on a 375 px screen the table scrolls inside its own container (overflow-x: auto), not the whole page.
