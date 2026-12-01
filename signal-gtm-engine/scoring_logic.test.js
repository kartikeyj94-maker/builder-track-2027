const assert = require("node:assert/strict");
const { scoreAccount, leadPriority } = require("./scoring_logic");
const keys = ["githubUsage", "cloudInfrastructure", "infrastructureAsCode", "kubernetes", "devopsPlatformOrSreInvestment"];
const cases = [
  ["Aha!",150,["confirmed","confirmed","confirmed","contradictory","confirmed"],"strongFit",100,"High Priority"],
  ["innRoad",102,["confirmed","confirmed","suggestive","confirmed","confirmed"],"strongFit",100,"High Priority"],
  ["CloudEagle.ai",89,["suggestive","suggestive","not found","not found","not found"],"moderateFit",15,"Low Priority"],
  ["Abacus.AI",289,["confirmed","suggestive","not found","not found","not found"],"disqualified",20,"Disqualified"],
  ["testRigor",346,["confirmed","not found","not found","not found","not found"],"disqualified",20,"Disqualified"]
];
for (const [name,count,statuses,fit,expected,priority] of cases) {
  const research = {technicalSignals: Object.fromEntries(keys.map((key,i) => [key,{status:statuses[i]}]))};
  const score = scoreAccount(research,count);
  assert.equal(score,expected,name);
  assert.equal(leadPriority(score,fit),priority,name);
}
assert.equal(scoreAccount({},51),15);
assert.equal(scoreAccount({},200),15);
assert.equal(scoreAccount({},50),0);
assert.equal(scoreAccount({},201),0);
assert.equal(scoreAccount({},undefined),0);
assert.equal(scoreAccount({technicalSignals:Object.fromEntries(keys.map(key=>[key,{status:"confirmed"}]))},100),100);
assert.equal(leadPriority(100,"disqualified"),"Disqualified");
assert.equal(leadPriority(80,"strongFit"),"High Priority");
assert.equal(leadPriority(50,"moderateFit"),"Medium Priority");
assert.equal(leadPriority(49,"moderateFit"),"Low Priority");
console.log("All scoring and priority assertions passed.");
