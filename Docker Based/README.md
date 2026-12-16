# Docker Based Components

&copy; David Bristow, 2019-2026

# Version

* 2.7.10- 2026-12-16
 
Docker based components are the partial realization of RAILS software model of an automated system to assist the model railroader achieve realism in the operation of a model railroad. These components are the micro-services that are conatinerized and typically run on a PC (Linux, Mac, or Windows) or Single Board Computer running Linux.

The three groups of docker components are: IoT Services, Data Services, Single Page Applications(SPAs), and Commercial off-the-shelf(COTS) as defined in the table below. All the Docker based components are highlighted with the rose colored background in the following figure.

![System Design](https://github.com/djbristow/RAILS/blob/master/Docker%20Based/micro-services-arch.png)

|Name |Title                                  |Port |Version|Date     |
|-----|----------------------------------------------------------|-----|-------|---------|
|SPAs|----------------------------------------------------------|
|MPPM|**M**odel **P**rojects and **P**urchase **M**anager allows a user to enter information about their projects and purchases|3008|4.4.2|2026-12-16|
|MRIM|**M**odel **R**ailroad **I**nventory **M**anager allows a user to enter information about their inventoried items|3001|5.6.8|2026-12-16|
|MRLM|**M**odel **R**ailroad **L**ayout **M**anager allows a user to enter information about their layout and control elements of it|3004|4.3.1|2026-12-16|
|RSRM|**R**olling**s**tock **R**FID **M**anager allows a user to match a RFID value to a rolling stock road name and number|3002|6.1.9|2026-12-16|
|MROM|**M**odel **R**ailroad **O**perations **M**anager allows a user to manage operations of a model railroad|3020|1.1.7|2026-12-16|
|Data Services|----------------------------------------------------------|
|MRFM|**M**odel **R**ailroad **F**ile **M**anager  allows the user to upload image files for the use by the MRIM component|3030|2.8.5|2026-12-16|
|PPDS|**P**lans and **P**urchases **D**ata **S**ervices  provides REST access to model railroad projects and purchases documents|3008|3.3.1|2026-12-16|
|RIDS|**R**ailroad **I**nventory **D**ata **S**ervices provides REST access to railroad inventory documents|3000|3.2.10|2026-12-16|
|RLDS|**R**ailroad **L**ayout **D**ata **S**ervices provides REST access to model railroad layout collections|3006|3.2.3|2026-12-16|
|RODS|**R**ailroad **O**perations **D**ata **S**ervices provides REST access to railroad operations documents|3040|1.1.8|2026-12-16|
|IoT Services|----------------------------------------------------------|
|IPAS|**I**oT **P**ublish **A**udio **S**ervices is an Express aplication that publishes mqtt Txt2Voice messages to the MQTT Broker.|3014|1.1.1|2026-12-16|
|IPLS|**I**oT **P**ublisher Turnout Panel **L**ight **S**ervices publishes light commands to a Turnout Panel Controller|3012|1.1.23|2026-10-21|
|IPTS|**I**oT **P**ublisher **T**urnout **S**ervices publishes turnout commands to a Turnout Controller|3011|2.1.24|2026-12-16|
|ISBS|**I**oT **S**ubscriber Turnout Panel **B**utton **S**ervices subscribes to turnout panel push button events and pushes them via a web-socket to the MRLM component|3012|2.0.18|2026-12-16|
|ISMS|**I**oT **S**ubscriber **M**icro-controller **S**ervices subscribes to micros and adds or updates micros collection in RAILS||3.0.34|2026-12-16|
|ISRS|**I**oT **S**ubscriber **R**FID **S**ervices subscribes to RFID tags and pushes them via a web-socket to the RSRM component|3005|2.2.3|2026-12-16|
|ISTS|**I**oT **S**ubscriber **T**urnout **S**ervices subscribes to turnout switch closures and pushes them via a web-socket to the MRLM component|3010|2.0.15|2026-12-16|
|COTS|----------------------------------------------------------|
|MongoDB|It is a document-oriented, operational database. MongoDB stores rich JSON-like documents that map naturally to the objects used in the other microservices.|27017|9.0.8|2026-12-04|
|NGINX|It is an open-source web server known for its high performance, stability, and low resource consumption used as a reverse proxy.|8080|1.31.8|2026-10-21|
|eclipse-mosquitto|It is is an open-source message broker that implements the MQTT protocol|1883|2.1.2|2026-04-15|

## License

    The code in this repository is licensed under the Apache License, Version 2.0 (the "License");
    you may not use this file except in compliance with the License.
    You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

    Unless required by applicable law or agreed to in writing, software
    distributed under the License is distributed on an "AS IS" BASIS,
    WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
    See the License for the specific language governing permissions and
    limitations under the License.

**NOTE**: This software depends on other packages that may be licensed under different open source licenses.

