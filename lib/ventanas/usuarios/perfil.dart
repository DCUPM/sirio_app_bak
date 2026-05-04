import 'package:flutter/material.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:prueba_adobe/ventanas/usuarios/modificarperfilalumno.dart';
import '../../constants/constants.dart' as cst;
import '../../api/hivebox/hive_box_api.dart' as hb;
import 'package:intl/intl.dart';

import 'modificarperfilprofesor.dart';


class ProfileScreen extends StatefulWidget {
  @override
  _ProfileScreenState createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  Map<String, dynamic>? userData;
  bool isLoading = true;

  @override
  void initState() {
    super.initState();
    fetchUserData();
  }

  Future<void> fetchUserData() async {
    try {
      final response = await http.get(
        Uri.parse('${cst.uriUserAndProfile}?include_overseer_name=true&mine_only=true'),
        headers: {cst.authHeader: '${cst.authTokenType} ${await _getToken()}'},
      );

      if (response.statusCode == 200) {
        final decoded = json.decode(response.body);

        Map<String, dynamic>? parsed;
        if (decoded is List && decoded.isNotEmpty) {
          final first = decoded[0];
          if (first is Map) parsed = Map<String, dynamic>.from(first);
        } else if (decoded is Map) {
          parsed = Map<String, dynamic>.from(decoded);
        }

        if (parsed == null) {
          throw Exception('Formato inesperado de respuesta del servidor');
        }

        setState(() {
          userData = parsed;
          isLoading = false;
        });
      } else {
        throw Exception('Error al cargar los datos del usuario');
      }
    } catch (e) {
      print(e);
      setState(() {
        isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final labelTextStyle = TextStyle(
      fontFamily: 'Poppins',
      color: Color(0xff2d3f69),
      fontSize: 20,
      fontWeight: FontWeight.w400,
    );

    final contentTextStyle = TextStyle(
      fontFamily: 'Poppins',
      fontSize: 16,
      fontWeight: FontWeight.w300,
      color: Colors.black,
    );

    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Perfil',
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
        actions: [
          IconButton(
            icon: Icon(Icons.edit, color: Colors.white),
            onPressed: () async {
              bool? result;
              if (userData!['profile']['tipo'] == 0) {
                // Redirigir a modificarperfilalumno.dart
                result = await Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (context) => ModificarAlumno(
                      user: userData!,
                    ),
                  ),
                );
              } else if (userData!['profile']['tipo'] == 1) {
                result = await Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (context) => ModificarProfesor(
                      user: userData!,
                    ),
                  ),
                );
              }
              if (result == true) {
                fetchUserData();
              }
            },
          ),
        ],
      ),
      body: isLoading
          ? Center(child: CircularProgressIndicator())
          : userData == null
          ? Center(child: Text('Error al cargar los datos'))
          : Padding(
        padding: EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: <Widget>[
            SizedBox(height: 20),
            Text(
              userData!['profile']['nombre'] ?? 'Dato Nombre',
              style: TextStyle(
                color: Color(0xff2d3f69),
                fontSize: 35,
                fontFamily: 'Poppins',
              ),
            ),
            SizedBox(height: 5),
            Text(
              userData!['profile']['apellidos'] ?? 'Dato Apellido',
              style: contentTextStyle.copyWith(fontSize: 18),
            ),
            SizedBox(height: 1),
            Container(
              padding: EdgeInsets.symmetric(horizontal: 10, vertical: 5),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  SizedBox(height: 10),
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(Icons.perm_identity, size: 20, color: Color(0xff2d3f69)),
                          SizedBox(width: 10),
                          Text(
                            'DNI:',
                            style: labelTextStyle,
                          ),
                        ],
                      ),
                      SizedBox(height: 5),
                      Text(
                        userData!['profile']['dni_nie_pasaporte'] ?? 'Dato DNI',
                        style: contentTextStyle,
                      ),
                      SizedBox(height: 15),
                    ],
                  ),
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(Icons.calendar_today, size: 20, color: Color(0xff2d3f69)),
                          SizedBox(width: 10),
                          Text(
                            'Fecha de nacimiento:',
                            style: labelTextStyle,
                          ),
                        ],
                      ),
                      SizedBox(height: 5),
                      Text(
                        formatFecha(userData!['profile']['fecha_nacimiento'] ?? 'Dato Fecha'),
                        style: contentTextStyle,
                      ),
                      SizedBox(height: 15),
                    ],
                  ),

                  // Hogar
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(Icons.house, size: 20, color: Color(0xff2d3f69)),
                           SizedBox(width: 10),
                          Text(
                            'Hogar:',
                            style: labelTextStyle,
                          ),
                        ],
                      ),
                      SizedBox(height: 5),
                      Text(
                        formatHogar(userData!['profile']['hogar']),
                        style: contentTextStyle,
                      ),
                      SizedBox(height: 15),
                    ],
                  ),

                  // Rol
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(Icons.person, size: 20, color: Color(0xff2d3f69)),
                           SizedBox(width: 10),
                          Text(
                            'Rol:',
                            style: labelTextStyle,
                          ),
                        ],
                      ),
                      SizedBox(height: 5),
                      Text(
                        userData!['profile']['tipo'] == 0 ? 'Alumno' : 'Profesor',
                        style: contentTextStyle,
                      ),
                      SizedBox(height: 15),
                    ],
                  ),

                  // Email
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(Icons.email, size: 20, color: Color(0xff2d3f69)),
                          SizedBox(width: 10),
                          Text(
                            'Email:',
                            style: labelTextStyle,
                          ),
                        ],
                      ),
                      SizedBox(height: 5),
                      Text(
                        userData!['email'] ?? 'Dato Email',
                        style: contentTextStyle,
                      ),
                      SizedBox(height: 10),
                    ],
                  ),
                  SizedBox(height: 10),
                  if (userData!['profile'] != null &&
                      userData!['profile']['tipo'] == 0 &&
                      userData!['profile']['overseers'] != null &&
                      (userData!['profile']['overseers'] is List) &&
                      (userData!['profile']['overseers'] as List).isNotEmpty)
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        SizedBox(height: 5),
                        Row(
                            children: [
                                Icon(Icons.school, size: 20, color: Color(0xff2d3f69)),
                                SizedBox(width: 10),
                                Text(
                                  'Tutor:',
                                  style: labelTextStyle,
                                ),
                              ],
                        ),
                        SizedBox(height: 5),
                        Text(
                          (userData!['profile']['overseers'] as List)
                              .map((e) {
                            if (e == null) return '';
                            if (e is String) {
                              final regex = RegExp(r"^\s*\d+\s*-\s*(.+)");
                              final match = regex.firstMatch(e);
                              if (match != null && match.groupCount >= 1) {
                                return match.group(1)!.trim();
                              }
                              if (e.contains('-')) {
                                final parts = e.split('-');
                                if (parts.length >= 2) return parts.sublist(1).join('-').trim();
                              }
                              return e.trim();
                            }
                            if (e is Map) {
                              if (e.containsKey('nombre')) return e['nombre'].toString();
                              if (e.containsKey('name')) return e['name'].toString();
                              if (e.containsKey('full_name')) return e['full_name'].toString();
                              if (e.containsKey('username')) return e['username'].toString();
                              return e.toString();
                            }

                            return e.toString();
                          }).where((s) => s.toString().trim().isNotEmpty).join(', '),
                          style: contentTextStyle,
                        ),
                        SizedBox(height: 10),
                      ],
                    ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
  Future<String> _getToken() async {
    String token = await hb.getFromBox(
        boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }
    return token;
  }

  String formatFecha(String fecha) {
    try {
      final parsedDate = DateTime.parse(fecha);
      return DateFormat('dd-MM-yyyy').format(parsedDate);
    } catch (e) {
      return 'Fecha inválida';
    }
  }

  String formatHogar(dynamic hogar) {
    if (hogar == null) return 'Dato Hogar';
    final s = hogar.toString();
    if (s == '0') return 'Pili Bergé';
    if (s == '1') return 'Mechu Herrero';
    return s;
  }
}