// Standalone JavaScript equivalent of the tested Clay formulas.
// No API calls or external dependencies.
function scoreAccount(research, employeeCount) {
  const signals = research?.technicalSignals;
  const confirmed = key => (signals?.[key]?.status || "").toLowerCase() === "confirmed";
  return (confirmed("githubUsage") ? 20 : 0)
    + (confirmed("cloudInfrastructure") ? 25 : 0)
    + (confirmed("devopsPlatformOrSreInvestment") ? 20 : 0)
    + (confirmed("infrastructureAsCode") || confirmed("kubernetes") ? 20 : 0)
    + (employeeCount >= 51 && employeeCount <= 200 ? 15 : 0);
}

function leadPriority(score, fit) {
  if (fit?.toLowerCase() === "disqualified") return "Disqualified";
  if (score >= 80) return "High Priority";
  if (score >= 50) return "Medium Priority";
  return "Low Priority";
}

module.exports = { scoreAccount, leadPriority };
