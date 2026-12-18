(function(){ var c=null,p=app.project; for(var i=1;i<=p.numItems;i++) if(p.item(i).name=="CRASIVA_2") c=p.item(i);
var on = (new File("/Users/yasaamedia/Desktop/Elyas/Crasiva/2-/VİDEO/music_on.flag")).exists, n=0;
for(var j=1;j<=c.numLayers;j++){ var L=c.layer(j); if(L.source && L.source.name=="music_house.mp3"){ L.audioEnabled=on; n++; } }
p.save(); var f=new File("/Users/yasaamedia/Desktop/Elyas/Crasiva/2-/VİDEO/toggle_out.txt"); f.open("w"); f.write("music "+on+" layers "+n); f.close(); })();
