#!/usr/bin/env bash
# Java 11+, isolated rule tests. Game callbacks and world state are simulated.
set -eu
compiled=${2:-}
root=$(cd "$(dirname "$0")/../.." && pwd)
if [ -n "$compiled" ]; then compiled=$(cd "$compiled" && pwd); fi
cd "${1:-$root/dsrc}/sku.0/sys.server/compiled/game/script/library"
work=$(mktemp -d)
trap 'rm -f "$work/CheckAccess.java" "$work/Rules.java" "$work/Check.java"; rmdir "$work"' EXIT
cat >"$work/Rules.java" <<'JAVA'
import java.util.*;
class Rules {
 static class obj_id {}
 static obj_id npc=new obj_id(), weapon=new obj_id(), player=new obj_id(), credited;
 static String name, flag, script;
 static int checks;
 static String getCurrentSceneName(){return "tatooine";}
 static String getConfigSetting(String section,String key){return "false";}
 static boolean denied(String k){return k.equals(flag);}
 static boolean isIdValid(obj_id o){return o!=null;}
 static boolean exists(obj_id o){return o!=null;}
 static boolean isMob(obj_id o){return true;}
 static boolean isPlayer(obj_id o){return denied("player");}
 static boolean isInWorld(obj_id o){return !denied("notInWorld");}
 static boolean isInWorldCell(obj_id o){return !denied("indoors");}
 static boolean isCreatureStatic(obj_id o){return denied("static");}
 static boolean isDead(obj_id o){return denied("dead");}
 static boolean isIncapacitated(obj_id o){return denied("incap");}
 static boolean isInvulnerable(obj_id o){return denied("invulnerable");}
 static String getCreatureName(obj_id o){return name;}
 static boolean aiHasPrimaryWeapon(obj_id o){return true;}
 static obj_id aiGetPrimaryWeapon(obj_id o){return denied("unarmed")?null:weapon;}
 static obj_id getCurrentWeapon(obj_id o){return null;}
 static boolean isDefaultWeapon(obj_id o){return denied("default");}
 static obj_id getMaster(obj_id o){return denied("master")?player:null;}
 static obj_id getOwner(obj_id o){return denied("owner")?player:denied("unowned")?null:o;}
 static obj_id getRiderId(obj_id o){return denied("rider")?player:null;}
 static obj_id getMountId(obj_id o){return denied("mount")?player:null;}
 static int pvpGetAlignedFaction(obj_id o){return denied("neutral")?0:1;}
 static int getWorldLocation(obj_id o){return 1;}
 static boolean hasObjVar(obj_id o,String k){return denied(k);}
 static boolean hasScript(obj_id o,String k){return !denied("noSoldier")&&k.equals("ai.soldier");}
 static String[] getScriptList(obj_id o){return new String[]{"ai.ai","systems.gcw.gcw_atmospheric_target",script};}
 static boolean blocked;
 static void setObjVar(obj_id o,String k,int v){blocked=true;}
 static class utils {
 static boolean hasScriptVar(obj_id o,String k){return denied(k);}
 static void setScriptVar(obj_id o,String k,obj_id v){credited=v;}
 static obj_id getObjIdScriptVar(obj_id o,String k){return credited;}
 }
 static class ai_lib {
 static int DIFFICULTY_BOSS=2;
 static int getDifficultyClass(obj_id o){return denied("boss")?2:0;}
 static String getSocialGroup(obj_id o){return "imperial";}
 static boolean isNpc(obj_id o){return !denied("creature");}
 }
 static class atmospheric_target_practice{static boolean isRatType(String n){return n.equals("womprat");}}
 static class combat{static boolean isRangedWeapon(obj_id o){return !denied("melee");}}
 static class vehicle{static boolean isVehicle(obj_id o){return denied("vehicle");}}
 static class pet_lib{static boolean isPet(obj_id o){return denied("pet");}}
 static class beast_lib{static boolean isBeast(obj_id o){return denied("beast");}}
 static class factions{static String IGNORE_PLAYER="ignorePlayer";}
 static class trial{static String PARENT="parent";}
 static class storyteller{static boolean isStorytellerNpc(obj_id o){return denied("storyteller");}}
 static class atmospheric_flight{
 static int FACTION_REBEL_HASH=2,FACTION_IMPERIAL_HASH=1;
 static boolean isBattlefieldLocation(int i){return denied("battlefield");}
 static boolean isRestussAirspace(int i){return denied("restuss");}
 }
 static boolean dataTableOpen(String p){return false;}
 static boolean dataTableHasColumn(String t,String c){return true;}
 static int dataTableGetNumRows(String t){return 0;}
 static String dataTableGetString(String t,int i,String k){return "";}
JAVA
sed -n '/private static final String TABLE/,$p' atmospheric_npc_targets.java | head -n -1 >>"$work/Rules.java"
cat >>"$work/Rules.java" <<'JAVA'
 static void check(boolean ok){checks++;if(!ok)throw new AssertionError(checks+" "+name+" "+flag+" "+script);}
 static void expect(int expected)throws Exception {check(resolve(npc)==expected);}
 public static void main(String[] args)throws Exception{
 name="stormtrooper";expect(DENY);
 for(String minimum:new String[]{null,"","typo","special_forces","Combatant","combatant"}){
   rules.clear();addRule(rules,name,"1","1","launcher",minimum);
   expect("combatant".equals(minimum)?COMBATANT|LAUNCHER_WITH_LOOT:LAUNCHER_WITH_LOOT);
 }
 rules.clear();addRule(rules,name,"0","0","launcher","combatant");expect(DENY);
 rules.clear();addRule(rules,"social:imperial","1","0","launcher","combatant");expect(COMBATANT|LAUNCHER);
 addRule(rules,name,"1","0","launcher","special_forces");expect(LAUNCHER);
 addRule(rules,name,"1","0","launcher","combatant");expect(DENY);
 rules.clear();
 addRule(rules,"social:imperial","1","1","launcher");expect(LAUNCHER_WITH_LOOT);
 flag="noSoldier";expect(DENY);flag=null;
 for(String[] row:new String[][]{{"0","0","launcher"},{"0","1","launcher"},{"1","1","rock"},{"1","x","launcher"},{"true","0","launcher"}}){
 rules.remove(name);addRule(rules,name,row[0],row[1],row[2]);expect(DENY);}
 rules.remove(name);addRule(rules,name,"1","0","launcher");expect(LAUNCHER);
 flag="unowned";expect(LAUNCHER);
 flag="owner";expect(DENY);
 flag=null;check(getOwner(npc)==npc);expect(LAUNCHER);
 flag="notInWorld";check(needsSpawnCheck(npc));expect(DENY);
 flag="creature";check(needsSpawnCheck(npc));expect(DENY);
 flag=null;expect(LAUNCHER);
 addRule(rules,name,"1","1","launcher");expect(DENY);
 rules.remove(name);addRule(rules,name,"1","1","launcher");expect(LAUNCHER_WITH_LOOT);
 for(String f:"player notInWorld indoors static dead incap invulnerable owner master mount rider neutral boss unarmed default melee pet beast vehicle creature quest.owner combat.zeroXP ignorePlayer parent gcw_participation_flag storyteller storytellerid battlefield restuss".split(" ")){
 flag=f;expect(DENY);}
 flag=null;
 for(String s:"theme_park.event conversation.guard quest.guard systems.gcw.gcw_patrol npc.vendor.merchant".split(" ")){
 script=s;expect(DENY);}
 script=null;
 for(String n:"womprat restuss_emperors_hand restuss_rebel_trooper_st3 gcw_city_imperial_1 quest_guard imperial_recruiter npc_vendor".split(" ")){
 name=n;addRule(rules,name,"1","1","launcher");expect(DENY);}
 check(!lootContributor(npc,player));recordKill(npc,player,true);check(lootContributor(npc,player)&&!blocked);
 check(!lootContributor(npc,new obj_id()));credited=null;
 recordKill(npc,player,false);check(blocked&&!lootContributor(npc,player));
 System.out.println(checks+" NPC rule and loot flag checks passed");
 }
}
JAVA
java -ea "$work/Rules.java"

# Run the production status and boundary helpers against simulated city state.
cd ..
{
cat <<'JAVA'
class Check {
 static final int PVPTYPE_DECLARED=2,PVPTYPE_COVERT=1;
 static class location { float x,z;String area;location(float a,float y,float b,String c,Object d){ x=a;z=b;area=c;} }
 static class gcw_city {
JAVA
grep -E 'public static final (float|location) .*ANNOUNCEMENT_(ORIGIN|RADIUS) =' systems/gcw/gcw_city.java
cat <<'JAVA'
 }
 static class gcw { static String CITY_BESTINE="B",CITY_KEREN="K",CITY_DEARIC="D",GCW_SEQUENCER_BESTINE="B",GCW_SEQUENCER_KEREN="K",GCW_SEQUENCER_DEARIC="D"; }
 static class obj_id {}
 static boolean active;
 static obj_id getPlanetByName(String p){return new obj_id();}
 static boolean exists(obj_id p){return true;}
 static boolean isIdValid(obj_id p){return p!=null;}
 static class utils{
 static obj_id stringToObjId(String p){return new obj_id();}
 static boolean hasScriptVar(obj_id p,String s){return active;}
 }
JAVA
sed -n '/private static boolean inActiveInvasion(/,/^    }/p; /private static boolean eligibleStatus(/,/^    }/p' library/atmospheric_base_turret.java
cat <<'JAVA'
 public static void main(String[] args)throws Exception{
  for(boolean b:new boolean[]{true,false}){
   active=b;
   for(int i=0;i<4;i++)assert eligibleStatus(i,b)==(i==2||b&&i==1);
   int j=0;
   for(location c:new location[]{gcw_city.BESTINE_ANNOUNCEMENT_ORIGIN,gcw_city.DEARIC_ANNOUNCEMENT_ORIGIN,gcw_city.KEREN_ANNOUNCEMENT_ORIGIN}){
    int r=new int[]{450,650,700}[j++];
    assert inActiveInvasion(c)==active;
    assert inActiveInvasion(new location(c.x+r,600,c.z,c.area,null))==active;
    assert !inActiveInvasion(new location(c.x+r+1,0,c.z,c.area,null));
   }
  }
  System.out.println("26 status and city boundary checks passed");
 }
}
JAVA
} >"$work/Check.java"
java -ea "$work/Check.java"

# Optional second argument is the compiled game directory containing script/.
# Resolve the actual bytecode without initializing native game services.
if [ -n "$compiled" ]; then
cd "$compiled"
cat >"$work/CheckAccess.java" <<'JAVA'
import java.lang.invoke.*;
import java.net.*;
import java.io.*;
class CheckAccess {
 public static void main(String[] args)throws Exception {
  URL[] root={new File(".").toURI().toURL()};
  ClassLoader parent=CheckAccess.class.getClassLoader();
  ClassLoader loader=new URLClassLoader(root,parent){
   public Class<?> loadClass(String n)throws ClassNotFoundException {
    if(n.equals("script.library.space_transition")) return findClass(n);
    return super.loadClass(n);
   }
  };
  Class<?> target=Class.forName("script.library.space_transition",false,loader);
  Class<?> caller=Class.forName("script.library.atmospheric_base_turret",false,parent);
  Class<?> obj=Class.forName("script.obj_id",false,parent);
  if(target.getClassLoader()==caller.getClassLoader())throw new AssertionError();
  System.out.println(MethodHandles.publicLookup().in(caller).findStatic(target,"shipCombatantFaction",MethodType.methodType(int.class,obj,obj)));
 }
}
JAVA
java -cp . "$work/CheckAccess.java"
fi
