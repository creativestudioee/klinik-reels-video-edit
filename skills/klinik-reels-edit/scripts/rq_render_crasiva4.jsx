(function(){
var V="/Users/yasaamedia/Desktop/Elyas/Crasiva/4-/Video/";
var out=new File(V+"rq_out.txt"); var msg="";
try {
 var p=app.project, c=null; for(var i=1;i<=p.numItems;i++) if(p.item(i).name=="CRASIVA_4") c=p.item(i);
 var rq=p.renderQueue; while(rq.numItems>0) rq.item(1).remove();
 var dest=(new File(V+"rq_target.txt")); dest.open("r"); var target=dest.read(); dest.close();
 var it=rq.items.add(c); var om=it.outputModule(1);
 try { om.applyTemplate("H.264 - Match Render Settings - 15 Mbps"); } catch(e){ msg+="tmpl "+e+"; "; }
 om.file=new File(target);
 rq.render();
 msg+="rendered "+target;
} catch(e){ msg+="ERR "+e.toString()+" line "+e.line; }
out.open("w"); out.write(msg); out.close();
})();
