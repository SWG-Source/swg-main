#!/usr/bin/env bash
# Run with Bash and Java 11+ from a checkout with DSRC available.
# Extract the real arithmetic and supply deterministic config and random values.
set -eu
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "${1:-$root/dsrc}/sku.0/sys.server/compiled/game/script/library"
work=$(mktemp -d)
trap 'rm -f "$work/Tuning.java"; rmdir "$work"' EXIT
cat > "$work/Tuning.java" <<'JAVA'
import java.util.*;
class Tuning {
 static Map<String,String> values=new HashMap<>();
 static int n;
 static void eq(float actual,float expected){
   n++; if(Math.abs(actual-expected)>.001 || !Float.isFinite(actual))throw new AssertionError(n+" "+actual+" expected "+expected);
 }
 static void set(String k,String v){values.put("atmosphericFlight"+k,v);}
 static String getConfigSetting(String section,String key){assert section.equals("GameServer");return values.get(key);}
 static int rand(int a,int b){assert a<b;return b;}
 static float rand(float a,float b){assert a<b;return b;}
 static class atmospheric_flight{
JAVA
sed -n '/public static final float MINIMUM_SHIP_TO_GROUND_SPEED/p; /public static float numericSetting(/,/^    }/p; /private static float minimumAttackSpeed(/,/^    }/p; /public static boolean isShipToGroundSpeedAllowed(/,/^    }/p' atmospheric_flight.java >> "$work/Tuning.java"
echo ' } static float RANGE=500;' >> "$work/Tuning.java"
sed -n '/private static final .* SOLDIER_.* = [0-9]/p; /private static int scaleObjectiveDamage(/,/^    }/p; /private static float damageMultiplier(/,/^    }/p; /private static float incomingDamage(/,/^    }/p; /private static int patrolDamage(/,/^    }/p; /private static float missileSetting(/,/^    }/p; /private static float soldierRange(/,/^    }/p; /private static int soldierLockInterval(/,/^    }/p; /private static float soldierMissileSpeed(/,/^    }/p; /private static float missileDamage(/,/^    }/p' atmospheric_base_turret.java >> "$work/Tuning.java"
cat >> "$work/Tuning.java" <<'JAVA'
 public static void main(String[] args)throws Exception{
  String incoming="PveGroundToShipDamageMultiplier",outgoing="PveShipToGroundDamageMultiplier",missile="NpcMissileDamageMultiplier";
  set("NpcMissileDamageMin","100");set("NpcMissileDamageMax","100");
  for(String v:new String[]{null,"","abc","-1","Infinity","NaN","0"}){
   for(String key:new String[]{incoming,outgoing,missile,"SoldierRange","SoldierMissileMinSpeed","SoldierLockMinSeconds"})set(key,v);
   eq(incomingDamage(100),100);eq(missileDamage(-1),100);eq(damageMultiplier("atmosphericFlight"+outgoing),1);
   eq(soldierRange(),200);eq(soldierMissileSpeed(2),75);eq(soldierLockInterval(false),24);
  }
  for(float v:new float[]{0.5f,1,1.25f,2.5f}){
   for(String key:new String[]{incoming,outgoing,missile})set(key,""+v);
   eq(incomingDamage(100),100*v);eq(missileDamage(-1),100*v);eq(incomingDamage(missileDamage(-1)),100*v*v);
   eq(scaleObjectiveDamage(100,v),100*v);eq(patrolDamage(100,10,v),100*v);eq(patrolDamage(100,100,v),300*v);
  }
  eq(patrolDamage(100,7,1),0);eq(patrolDamage(100,7.01f,1),100);eq(patrolDamage(100,Float.NaN,1),0);
  set("MinimumAttackSpeed","3.5");eq(patrolDamage(100,3.5f,1),0);eq(patrolDamage(100,3.6f,1),100);
  set("MinimumAttackSpeed","nan");eq(patrolDamage(100,7,1),0);
  eq(scaleObjectiveDamage(10.4f,2.5f),26);eq(patrolDamage(10.4f,10,2.5f),26);
  set("SoldierRange","501");eq(soldierRange(),200);set("SoldierRange","150.5");eq(soldierRange(),150.5f);
  set("SoldierLockMinSeconds","40");eq(soldierLockInterval(false),24);eq(soldierLockInterval(true),36);
  set("SoldierLockMaxSeconds","40");eq(soldierLockInterval(true),40);
  set("SoldierLockMinSeconds","15");eq(soldierLockInterval(false),15);eq(soldierLockInterval(true),40);
  set("SoldierMissileMinSpeed","110");eq(soldierMissileSpeed(0),100);eq(soldierMissileSpeed(2),75);
  set("SoldierMissileMaxSpeed","120");eq(soldierMissileSpeed(1),115);eq(soldierMissileSpeed(2),110);eq(soldierMissileSpeed(-1),120);
  set("SoldierMissileMinSpeed","120");eq(soldierMissileSpeed(-1),120);
  System.out.println(n+" tuning checks passed");
 }
}
JAVA
java -ea "$work/Tuning.java"
