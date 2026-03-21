import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../../constants/constants.dart' as cst;
import '../../../api/hivebox/hive_box_api.dart' as hb;
import 'modificarobjetivos.dart';

class GestionObjetivos extends StatefulWidget {
  @override
  _GestionObjetivosState createState() => _GestionObjetivosState();
}

class _GestionObjetivosState extends State<GestionObjetivos> {
  List<dynamic> _objectives = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _fetchObjectives();
  }

  Future<void> _fetchObjectives() async {
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }
      final url = Uri.parse(cst.uriObjectivesTasksList);
      final response = await http.get(
          url, headers: {cst.authHeader: '${cst.authTokenType} $token'});
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          _objectives = data;
          _isLoading = false;
        });
      } else {
        throw Exception('Error: Failed to fetch objectives.');
      }
    } catch (e) {
      setState(() {
        _isLoading = false;
      });
      print(e);
    }
  }

  Future<List<Widget>> _buildUsersList(String objectiveId) async {
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }

      final url = Uri.parse('${cst.uriObjectivesList}?objective_id=$objectiveId&show_profile=true');
      final response = await http.get(
          url, headers: {cst.authHeader: '${cst.authTokenType} $token'});

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final users = data[0]['users'] ?? {};

        if (users.isEmpty) {
          return [
            Text(
              'No hay alumnos asignados.',
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontSize: 16,
                  fontWeight: FontWeight.w300,
                  color: Colors.black,
                ),
            ),
          ];
        }

        return users.values.map<Widget>((user) {
          if (user is Map) {
            final nombreCompleto = '${user['nombre'] ?? 'Nombre desconocido'} ${user['apellidos'] ?? ''}';
            return Text(
              '- $nombreCompleto',
                style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            );
          } else {
            return Text(
              'Datos de usuario inválidos.',
              style: TextStyle(fontFamily: 'Poppins', color: Colors.red),
            );
          }
        }).toList();
      } else {
        throw Exception('Error: Failed to fetch users.');
      }
    } catch (e) {
      print(e);
      return [
        Text(
          'Error al cargar los alumnos.',
          style: TextStyle(fontFamily: 'Poppins', color: Colors.red),
        ),
      ];
    }
  }

  void _showObjectiveDetails(BuildContext context, Map<String, dynamic> objective) async {
    List<Widget> content = [];

    content.add(Wrap(
      children: [
        Text(
          'Descripción: ',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontSize: 16,
            fontWeight: FontWeight.w400,
            color: Colors.black,
          ),
        ),
        Text(
          '${objective['descripcion'] ?? 'Sin descripción'}',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontSize: 16,
            fontWeight: FontWeight.w300,
            color: Colors.black,
          ),
        ),
      ],
    ));
    content.add(SizedBox(height: 10));

    content.add(Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Tareas Asociadas:',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontSize: 16,
            fontWeight: FontWeight.w400,
            color: Colors.black,
          ),
        ),
        SizedBox(height: 6),
        if (objective['tasks'] != null && objective['tasks'].isNotEmpty)
          ...objective['tasks'].map<Widget>((task) {
            return Text(
              '- ${task['cabecera']}',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 16,
                fontWeight: FontWeight.w300,
                color: Colors.black,
              ),
            );
          }).toList()
        else
          Text(
            'No hay tareas asociadas.',
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
          ),
      ],
    ));
    content.add(SizedBox(height: 10));

    content.add(Wrap(
      children: [
        Text(
          'Alumnos: ',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontSize: 16,
            fontWeight: FontWeight.w400,
            color: Colors.black,
          ),
        ),
      ],
    ));
    content.add(SizedBox(height: 5));

    final usersList = await _buildUsersList(objective['id'].toString());
    content.addAll(usersList);

    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Center(
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: Text(
                objective['nombre'],
                style: TextStyle(
                  fontFamily: 'Poppins',
                  color: Color(0xff2d3f69),
                  fontSize: 18,
                ),
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
              ),
            ),
          ),
          content: SingleChildScrollView(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: content,
            ),
          ),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(context).pop();
              },
              child: Text(
                'Cerrar',
                style: TextStyle(fontFamily: 'Poppins'),
              ),
            ),
          ],
        );
      },
    );
  }

  void _showDeleteConfirmation(BuildContext context, Map<String, dynamic> objective) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Text(
            'Confirmación de eliminación',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              fontFamily: 'Poppins',
              color: Color(0xff2d3f69),
            ),
          ),
          content: Text(
            '¿Estás seguro de que quieres eliminar el objetivo ${objective['nombre']}?',
            textAlign: TextAlign.center,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
          ),
          actions: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                TextButton(
                  style: ButtonStyle(
                    backgroundColor: MaterialStateProperty.all(Color(0xff2d3f69)),
                  ),
                  onPressed: () async {
                    Navigator.of(context).pop();
                    await _deleteObjective('${cst.uriDeleteObjective}${objective['id']}/');
                  },
                  child: Text(
                    'Eliminar',
                    style: TextStyle(color: Colors.white),
                  ),
                ),
                TextButton(
                  onPressed: () {
                    Navigator.of(context).pop();
                  },
                  child: Text('Cancelar'),
                ),
              ],
            ),
          ],
        );
      },
    );
  }

  Future<void> _deleteObjective(String uri) async {
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }
      final response = await http.delete(
          Uri.parse(uri), headers: {cst.authHeader: '${cst.authTokenType} $token'});
      if (response.statusCode == 204) {
        _fetchObjectives(); // Recarga la lista de objetivos

        // Muestra el pop-up de éxito
        showDialog(
          context: context,
          builder: (BuildContext context) {
            return AlertDialog(
              title: Text(
                'Objetivo eliminado',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  fontFamily: 'Poppins',
                  color: Color(0xff2d3f69),
                ),
              ),
              content: Text(
                'El objetivo se ha eliminado correctamente.',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontSize: 16,
                  fontWeight: FontWeight.w300,
                  color: Colors.black,
                ),
              ),
              actions: [
                TextButton(
                  onPressed: () {
                    Navigator.of(context).pop(); // Cierra el pop-up
                  },
                  child: Text('Aceptar'),
                ),
              ],
            );
          },
        );
      } else {
        throw Exception('Error: Failed to delete objective.');
      }
    } catch (e) {
      print(e);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Gestión de Objetivos',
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
      body: _isLoading
          ? Center(child: CircularProgressIndicator())
          : _objectives.isEmpty
          ? Center(
        child: Text(
          'No hay objetivos disponibles.',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontSize: 16,
            color: Colors.black,
          ),
        ),
      )
          : ListView.builder(
        padding: const EdgeInsets.symmetric(vertical: 16.0),
        itemCount: _objectives.length,
        itemBuilder: (context, index) {
          final objective = _objectives[index];
          return Padding(
            padding: const EdgeInsets.symmetric(
                horizontal: 16.0, vertical: 8.0),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                GestureDetector(
                  onTap: () {
                    _showObjectiveDetails(context, objective);
                  },
                  child: Text(
                    objective['nombre'],
                    style: TextStyle(
                      fontSize: 18,
                      fontFamily: 'Poppins',
                      color: Color(0xff2d3f69),
                    ),
                  ),
                ),
                Row(
                  children: [
                    IconButton(
                      icon: Icon(Icons.edit, color: Color(0xff2d3f69)),
                      onPressed: () async {
                        final result = await Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (context) => ModificarObjetivo(objetivo: objective),
                          ),
                        );
                        if (result == true) {
                          setState(() {
                            // Actualiza la lista de objetivos o la vista
                            _fetchObjectives(); // Método para recargar los datos
                          });
                        }
                      },
                    ),
                    IconButton(
                      icon: Icon(Icons.delete, color: Color(0xff2d3f69)),
                      onPressed: () {
                        _showDeleteConfirmation(context, objective);
                      },
                    ),
                  ],
                ),
              ],
            ),
          );
        },
      ),
    );
  }
}