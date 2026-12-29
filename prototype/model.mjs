/** @main Build an independent synthetic case for a numeric scenario index. No external reads. */
export function sample(n) {
  return {n,id:'TF-'+(1042+n),name:['Cedar Lane Printworks','Pine Hill Books','North Street Storage','Willow Foundry'][n],
    coverage:'Property',category:'Other',date:'2027-03-01',location:'18 Mill Road, Boston, MA',
    use:['Printing workshop','Bookshop','Warehouse','Metalworking'][n],broker:'Alex Brooks',agency:'Elm Insurance',
    value:[0,2,12,3][n],claims:n!==0,files:['Application.pdf','Schedule.xlsx'],status:'Draft',
    history:[],reviews:[],labels:[],question:'',reply:'',sent:'',level:0,verified:false}
}
/** @helper Given a case, return its minimum review tier index for the decision form. */
export function tier(s) {
  return s.value>50 ? 2 : s.value>10 || s.n===3 ? 1 : 0
}
/** @helper Derive synthetic advice for a case. Return a display string, never a decision. */
export function advice(s) {
  if(!s.claims || (s.n===0 && !s.verified)) return 'Unavailable'
  return tier(s)>s.level ? 'Refer' : 'Quote'
}
