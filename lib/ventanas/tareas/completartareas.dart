import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../constants/constants.dart' as cst;
import '../../api/hivebox/hive_box_api.dart' as hb;

class CompletarTareasScreen extends StatefulWidget {
  @override
  _CompletarTareasScreenState createState() => _CompletarTareasScreenState();
}

class _CompletarTareasScreenState extends State<CompletarTareasScreen> {
  List<dynamic> normalTasks = [];
  bool isLoading = true;

  @override
  void initState() {
    super.initState();
    fetchTasks();
  }

  Future<void> fetchTasks() async {
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }
      final url = Uri.parse(
          '${cst.uriTasksList}?show_profile=true&state=delivered');
      final response = await http.get(
          url, headers: {cst.authHeader: '${cst.authTokenType} $token'});
      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        setState(() {
          normalTasks = data['normal_tasks'];
          isLoading = false;
        });
      } else {
        throw Exception('Error al obtener las tareas');
      }
    } catch (e) {
      setState(() {
        isLoading = false;
      });
      print(e);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Completar Tareas',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
          color: Colors.white,
        ),
      ),
      body: isLoading
          ? Center(child: CircularProgressIndicator())
          : Column(
        children: [
          SizedBox(height: 20), // Espacio adicional
          Expanded(
            child: ListView.builder(
              itemCount: normalTasks.length,
              itemBuilder: (context, index) {
                final task = normalTasks[index];
                final profile = task['users'].values.first['profile'];
                return ExpansionTile(
                  title: Padding(
                    padding: const EdgeInsets.only(left: 16.0), // Espacio adicional a la izquierda
                    child: Text(
                      task['cabecera'],
                      style: TextStyle(
                        fontSize: 18,
                        fontFamily: 'Poppins',
                        fontWeight: FontWeight.bold,
                        color: const Color(0xff2d3f69),
                      ),
                    ),
                  ),
                  children: [
                    Padding(
                      padding: const EdgeInsets.only(left: 30.0, top: 8.0, bottom: 8.0), // Espacio igual al de las cabeceras
                      child: Align(
                        alignment: Alignment.centerLeft,
                        child: GestureDetector(
                          onTap: () {
                            showDialog(
                              context: context,
                              builder: (BuildContext context) {
                                return AlertDialog(
                                  title: Text('Completar tarea'),
                                  content: Column(
                                    mainAxisSize: MainAxisSize.min,
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Text('Alumno: ${profile['nombre']} ${profile['apellidos']}'),
                                      Text('Tarea: ${task['cabecera']}'),
                                      Text('Descripción: ${task['cuerpo']}'),
                                    ],
                                  ),
                                  actions: [
                                    TextButton(
                                      onPressed: () {
                                        Navigator.of(context).pop();
                                      },
                                      child: Text('Cerrar'),
                                    ),
                                  ],
                                );
                              },
                            );
                          },
                          child: Text(
                            '${profile['nombre']} ${profile['apellidos']}',
                            style: TextStyle(
                              fontSize: 18,
                              fontFamily: 'Poppins',
                              color: Color(0xff2d3f69),
                            ),
                          ),
                        ),
                      ),
                    ),
                  ],
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}